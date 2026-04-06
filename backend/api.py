from json import dumps
from bottle import run, static_file
from bottle import get, post, delete, patch
from bottle import request, response
from db.config import ServerConfig
from db.query import Query
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

def start_server(server_config:ServerConfig, queries:Query):
    @get('/')
    def home_page():
        return static_file(filename='index.html', root= str(BASE_DIR /'frontend'/'dist'))

    @get('/favicon.ico')
    def icon():
        return static_file(filename='favicon.png', root= str(BASE_DIR /'frontend'/'dist'))

    @get('/assets/<filename>')
    def static_files(filename:str):
        return static_file(filename=filename, root= str(BASE_DIR /'frontend'/'dist'/'assets'))

    @get('/data/<schema>/<table>')
    def selecting(schema:str, table:str):
        filters = dict(request.query) #type: ignore
        data = queries.selector(schema, table, allow_no_filters=True, **filters)
        return dumps(data)
    
    @post('/data/<schema>/<table>')
    def inserting(schema:str, table:str):
        values = request.json or {}
        result = queries.inserter(schema,table, **values)
        return dumps(result)
    
    @delete('/data/<schema>/<table>')
    def deleting(schema:str, table:str):
        filters = dict(request.query) #type: ignore
        result = queries.deleter(schema, table, allow_no_filters=False, **filters)
        return dumps({'rows deleted' : result})
    
    @patch('/data/<schema>/<table>')
    def updating(schema:str, table:str):
        filters = dict(request.query) #type: ignore
        values = request.json or {}
        result = queries.updater(schema,table,values,filters)
        return dumps({'lines modified' : result})
    
    @get('/metadata/')
    def get_schemas():
        raw_schemas = queries.data_fetcher.get_schema_names()
        schemas = [schema for schema in raw_schemas if schema != "information_schema"]
        return dumps({'schemas' : schemas})
    
    @get('/metadata/<schema>')
    def get_tables(schema:str):
        tables = queries.data_fetcher.get_table_names(schema)
        return dumps({f'schemas : {schema}' : tables})
    
    @get('/metadata/<schema>/<table>')
    def get_table(schema:str, table:str):
        raw_columns = queries.data_fetcher.get_columns_details(schema, table)
        columns = [column.to_dict() for column in raw_columns]
        return dumps({f'schema: {schema}, table: {table}' : columns})
    
    run(host=server_config.host, port=server_config.port)