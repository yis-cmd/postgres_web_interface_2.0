from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from db.column_details import ColumnDetails

class Base(DeclarativeBase):
    def to_dict(self):
        return {column.name:getattr(self, column.name) for column in self.__table__.columns}
    
ModelType = type[Base]

def to_class_name(name:str) -> str:
    parts = name.split('_')
    return "".join(part.capitalize() for part in parts)

def conv_str_to_type(type_name:str) -> type:
    STR_TO_TYPE:dict[str,type] = {
    'int': int,
    'str': str,
    'bool': bool,
    'float': float,
    # 'datetime': datetime.datetime,
    # 'date': datetime.date,
    # 'UUID': uuid.UUID,
    'dict': dict,
    'list': list
    }
    correct_type = STR_TO_TYPE.get(type_name)
    if correct_type:
        return correct_type
    else:
        raise ValueError(f"Unsupported type: {type_name}")

def make_model(schema_name: str, table_name:str, columns_details:list[ColumnDetails]) -> ModelType:
    annotations = {}
    attrs = {}
    for column in columns_details:
        py_type = conv_str_to_type(column.column_type)
        annotations[column.name] = Mapped[py_type]
        attrs[column.name] = mapped_column(
            primary_key=column.pk,
            nullable= False if column.pk else column.nullable
        )
    return type(
        to_class_name(table_name),
        (Base,),
        {
            '__tablename__' : table_name,
            '__table_args__' : {'schema' : schema_name},
            '__annotations__' : annotations,
            **attrs
        }
    )
