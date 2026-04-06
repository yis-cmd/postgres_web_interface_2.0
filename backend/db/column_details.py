from __future__ import annotations
from dataclasses import dataclass
from typing import Any, TypedDict

class ColumnDetailsDict(TypedDict):
    name : str
    column_type : str
    nullable : bool
    default : Any | None
    is_writable : bool
    is_required : bool
    pk : bool

@dataclass
class ColumnDetails:
    name : str
    column_type : str
    nullable : bool
    default : Any | None
    is_writable : bool
    is_required : bool
    pk : bool

    def to_dict(self) -> ColumnDetailsDict:
        return {
            'name' : self.name,
            'column_type' : self.column_type,
            'nullable' : self.nullable,
            'default' : self.default,
            'is_writable' : self.is_writable,
            'is_required' : self.is_required,
            'pk' : self.pk
        }
    
    @classmethod
    def from_dict(cls, column_dict:ColumnDetailsDict) -> ColumnDetails:
        return cls(**column_dict)