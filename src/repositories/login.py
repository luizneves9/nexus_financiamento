def buscar_usuario(query, conn, parametros):
    '''Interação com o banco de dados para retornar um usuário (ou None).'''
    return conn.execute(query, parametros).mappings().first()
