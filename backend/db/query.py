from sqlalchemy.orm import sessionmaker
from sqlalchemy import select, update, delete
from db.make_tables import ModelType, make_model
from sqlalchemy.sql.elements import ColumnElement
from sqlalchemy.engine import CursorResult
from typing import cast
from db.data_fetch import DatabaseInspector

class Query:
    def __init__(self, data_fetcher:DatabaseInspector):
        self.Session = sessionmaker(bind=data_fetcher.engine)
        self.data_fetcher = data_fetcher
        self._models:dict[tuple[str,str], ModelType] = {}

    def _validate_columns(
            self, model:ModelType,
            allow_no_filters:bool = False,
            filters:dict | None = None, 
            values:dict | None = None
            ):
        valid_columns = {col.name for col in model.__table__.columns}
        data = set()
        if filters:
            data = data | set(filters.keys())
        if values:
            data = data | set(values.keys())
        if not data and not allow_no_filters:
            raise ValueError("validator got no arguments")
        invalid = data - valid_columns
        if invalid:
            raise AttributeError(f"trying to use invalid columns: {invalid}")
    
    def _create_filter_list(self, model:ModelType, filters:dict) -> list[ColumnElement[bool]]:
        return [
            getattr(model, key) == value 
            for key, value in filters.items()
            ]
    
    def _get_model(self, schema, table):
        key = (schema, table)
        if key in self._models:
            return self._models[key]
        else:
            column_details = self.data_fetcher.get_columns_details(schema, table)
            new_model = make_model(schema, table, column_details)
            self._models[key] = new_model
            return new_model
        
    def selector(self, schema:str, table:str, allow_no_filters:bool=True, **filters) -> list[dict]:
        model = self._get_model(schema, table)
        self._validate_columns(model, filters=filters, allow_no_filters=allow_no_filters)
        filters_list = self._create_filter_list(model, filters)
        with self.Session() as session:
            stmt = select(model).where(*filters_list)
            results = session.execute(stmt).scalars().all()
        return [r.to_dict() for r in results]

    def inserter(self, schema:str, table:str, **values) -> dict:
        model = self._get_model(schema, table)
        self._validate_columns(model, values=values)
        with self.Session() as session:
            obj = model(**values)
            session.add(obj)
            session.commit()
            session.refresh(obj)
        return obj.to_dict()
    
    def updater(self, schema:str, table:str, values:dict, filters:dict, allow_no_filters:bool = False) -> int:
        model = self._get_model(schema, table)
        if not values:
            raise ValueError('updater requires values')
        self._validate_columns(model,values=values,filters=filters, allow_no_filters=allow_no_filters)
        filters_list = self._create_filter_list(model, filters)
        with self.Session() as session:
            stmt = update(model).where(*filters_list).values(**values)
            result = cast(CursorResult, session.execute(stmt))
            session.commit()
        return result.rowcount
    
    def deleter(self, schema:str, table:str, allow_no_filters:bool = False, **filters) -> int:
        model = self._get_model(schema, table)
        self._validate_columns(model, filters=filters,allow_no_filters=allow_no_filters)
        filters_list = self._create_filter_list(model, filters)
        with self.Session() as session:
            stmt = delete(model).where(*filters_list)
            result = cast(CursorResult, session.execute(stmt))
            session.commit()
        return result.rowcount