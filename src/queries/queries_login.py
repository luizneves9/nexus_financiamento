# Login pelo cadastro único do Sistema Nexus (schema nexus do banco fin, repositório nexus_portal):
# usuários em nexus.usuarios e acesso ao módulo em nexus.usuario_modulos (modulo = 'financiamento').
# permitido = false: usuário existe, mas sem permissão no Financiamento (volta ao portal).
# O login e o cadastro de senha ficam no portal; aqui só se confere o usuário do cookie.
SELECT_USUARIO = '''
	SELECT u.id, u.usuario, u.senha_hash, u.ativo,
		EXISTS (
			SELECT 1 FROM nexus.usuario_modulos um
			WHERE um.id_usuario = u.id AND um.modulo = 'financiamento'
		) AS permitido
	FROM nexus.usuarios u
	WHERE u.usuario = :usuario
'''
