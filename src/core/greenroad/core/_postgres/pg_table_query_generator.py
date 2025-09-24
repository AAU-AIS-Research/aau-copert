from typing import Iterable
from sqlalchemy import ForeignKey, ForeignKeyConstraint, Table


class PgTableQueryGenerator:
    def __init__(self, table: Table) -> None:
        self.__table = table

    @property
    def table(self) -> Table:
        return self.__table

    def drop_fkeys_query(self) -> str:
        query = f'ALTER TABLE "{self.table.schema}"."{self.table.name}"'
        fk: ForeignKeyConstraint # For typing purposes only
        for fk in self.table.foreign_key_constraints:
            query += f"\n\tDROP CONSTRAINT IF EXISTS {fk.name},"
        return query[:-1] + ";"


    def add_fkeys_query(self) -> str:
        query = f'ALTER TABLE "{self.table.schema}"."{self.table.name}"'
        fk: ForeignKeyConstraint
        for fk in self.table.foreign_key_constraints:
            ref: Table = fk.referred_table
            target_cols = self.__get_target_columns(fk)

            [c for c in fk.elements]
            query += f'\n\tADD CONSTRAINT {fk.name} FOREIGN KEY ({", ".join(fk.column_keys)}) REFERENCES "{ref.schema}"."{ref.name}" ({", ".join(target_cols)}),'
        
        return query[:-1] + ";"

    def __get_target_columns(self, fk_constraint: ForeignKeyConstraint) -> Iterable[str]:
        fk: ForeignKey
        for fk in fk_constraint.elements:
            yield fk.column.name