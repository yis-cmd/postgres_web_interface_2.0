from typing import Any

from sqlalchemy import create_engine, inspect
from db.config import DatabaseSettings
from db.column_details import ColumnDetails
from sqlalchemy.engine.interfaces import ReflectedColumn

class DatabaseInspector:
    def __init__(self, db_config:DatabaseSettings) -> None:
        database_url = f"postgresql+psycopg://{db_config.username}:{db_config.password}@{db_config.host}/{db_config.name}"
        self.engine = create_engine(database_url)
        self._inspector = inspect(self.engine)

    def get_schema_names(self) -> list[str]:
        return self._inspector.get_schema_names()
    
    def get_table_names(self, schema_name:str) -> list[str]:
        return self._inspector.get_table_names(schema=schema_name)
    
    def _is_writable(self, identity:Any | None, generated:Any | None) -> bool:
        return ( 
                identity is None and
                generated is None
            )
    
    def _is_required(self, nullable:bool, default:Any | None, is_writable:bool) -> bool:
        return (
                not nullable and
                default is None and
                is_writable
            )
    
    def _define_column_type(self, col_type_obj) -> str:
        try:
            return col_type_obj.python_type.__name__
        except (NotImplementedError, AttributeError):
            return str(col_type_obj)
        
    def _construct_column_details(self, column:ReflectedColumn, pk_columns:list[str]) -> ColumnDetails:
        name = column.get('name') 
        col_type_obj = column.get('type')
        col_type = self._define_column_type(col_type_obj)
        nullable = column.get('nullable')
        default = column.get('default')
        identity = column.get('identity')
        generated = column.get('generated')
        is_writable = self._is_writable(identity, generated)
        is_required = self._is_required(nullable, default, is_writable)
        pk = name in pk_columns
        return ColumnDetails(
            name=name,
            column_type=col_type,
            nullable=nullable,
            default=default,
            is_writable=is_writable,
            is_required=is_required,
            pk = pk
        )
    def _construct_columns_details(self, columns:list[ReflectedColumn], pk_columns:list[str]) -> list[ColumnDetails]:
        return [self._construct_column_details(column, pk_columns) for column in columns]

    def get_columns_details(self, schema_name:str, table_name:str) -> list[ColumnDetails]:
        columns = self._inspector.get_columns(schema=schema_name,table_name=table_name)
        raw_pk_columns = self._inspector.get_pk_constraint(schema=schema_name, table_name=table_name)
        pk_columns = raw_pk_columns.get('constrained_columns', [])
        return self._construct_columns_details(columns, pk_columns)