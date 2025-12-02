"""
Script de migração do banco de dados
Adiciona campo login à tabela usuarios
"""
from sqlalchemy import text
from app.database import engine


def migrate_add_login_field():
    """Adiciona campo login à tabela usuarios se não existir"""
    with engine.connect() as conn:
        try:
            # Verificar se a coluna login já existe
            result = conn.execute(text("PRAGMA table_info(usuarios)"))
            columns = [row[1] for row in result]
            
            if 'login' not in columns:
                print("🔄 Adicionando campo 'login' à tabela usuarios...")
                
                # SQLite não suporta ALTER TABLE ADD COLUMN com NOT NULL diretamente
                # Primeiro adicionamos como nullable
                conn.execute(text("ALTER TABLE usuarios ADD COLUMN login VARCHAR(50)"))
                conn.commit()
                
                # Atualizar login para usuários existentes
                # Buscar todos os usuários e gerar login para cada um
                result = conn.execute(text("SELECT id, email FROM usuarios"))
                usuarios = result.fetchall()
                
                for usuario_id, email in usuarios:
                    if email and email == 'admin@admin.com':
                        login = 'admin'
                    elif email and '@' in email:
                        # Pegar parte antes do @ e garantir unicidade
                        base_login = email.split('@')[0].lower().strip()
                        login = base_login
                        counter = 1
                        # Verificar se login já existe
                        while True:
                            check = conn.execute(
                                text("SELECT id FROM usuarios WHERE login = :login AND id != :id"),
                                {"login": login, "id": usuario_id}
                            )
                            if not check.fetchone():
                                break
                            login = f"{base_login}{counter}"
                            counter += 1
                    else:
                        # Gerar login baseado no ID
                        login = f"usuario{usuario_id}"
                    
                    conn.execute(
                        text("UPDATE usuarios SET login = :login WHERE id = :id"),
                        {"login": login, "id": usuario_id}
                    )
                conn.commit()
                
                # Criar índice único
                try:
                    conn.execute(text("CREATE UNIQUE INDEX IF NOT EXISTS ix_usuarios_login ON usuarios(login)"))
                    conn.commit()
                except Exception as e:
                    # Índice pode já existir
                    pass
                
                print("✅ Campo 'login' adicionado com sucesso!")
            else:
                print("✅ Campo 'login' já existe na tabela usuarios")
                
        except Exception as e:
            print(f"⚠️ Erro ao migrar: {e}")
            # Tentar fazer rollback
            try:
                conn.rollback()
            except:
                pass
            raise


def migrate_make_email_nullable():
    """Torna campo email nullable no banco de dados"""
    from sqlalchemy import text
    from app.database import engine
    
    with engine.connect() as conn:
        try:
            # Verificar se a coluna email tem constraint NOT NULL
            result = conn.execute(text("PRAGMA table_info(usuarios)"))
            columns = {row[1]: (row[2], row[3]) for row in result}  # nome: (tipo, notnull)
            
            if 'email' in columns:
                tipo, notnull = columns['email']
                if notnull == 1:  # NOT NULL está ativo
                    print("🔄 Tornando campo 'email' nullable na tabela usuarios...")
                    
                    # SQLite não permite ALTER COLUMN, então precisamos recriar a tabela
                    # 1. Criar nova tabela com email nullable
                    conn.execute(text("""
                        CREATE TABLE usuarios_new (
                            id INTEGER PRIMARY KEY,
                            nome VARCHAR(100) NOT NULL,
                            login VARCHAR(50) UNIQUE NOT NULL,
                            email VARCHAR(100),
                            senha_hash VARCHAR(255) NOT NULL,
                            ativo BOOLEAN DEFAULT 1,
                            data_criacao DATETIME DEFAULT CURRENT_TIMESTAMP
                        )
                    """))
                    conn.commit()
                    
                    # 2. Copiar dados da tabela antiga para a nova
                    conn.execute(text("""
                        INSERT INTO usuarios_new (id, nome, login, email, senha_hash, ativo, data_criacao)
                        SELECT id, nome, login, email, senha_hash, ativo, data_criacao
                        FROM usuarios
                    """))
                    conn.commit()
                    
                    # 3. Dropar tabela antiga
                    conn.execute(text("DROP TABLE usuarios"))
                    conn.commit()
                    
                    # 4. Renomear nova tabela
                    conn.execute(text("ALTER TABLE usuarios_new RENAME TO usuarios"))
                    conn.commit()
                    
                    # 5. Recriar índices e constraints
                    try:
                        conn.execute(text("CREATE UNIQUE INDEX IF NOT EXISTS ix_usuarios_login ON usuarios(login)"))
                        conn.execute(text("CREATE UNIQUE INDEX IF NOT EXISTS ix_usuarios_email ON usuarios(email) WHERE email IS NOT NULL"))
                        conn.commit()
                    except Exception as e:
                        print(f"⚠️ Aviso ao recriar índices: {e}")
                    
                    print("✅ Campo 'email' agora é nullable!")
                else:
                    print("✅ Campo 'email' já é nullable")
            else:
                print("⚠️ Campo 'email' não encontrado na tabela usuarios")
                
        except Exception as e:
            print(f"⚠️ Erro ao migrar email para nullable: {e}")
            try:
                conn.rollback()
            except:
                pass
            # Não levantar erro para não bloquear inicialização


def migrate_add_lote_data_fechamento():
    """Adiciona campo data_fechamento à tabela lotes se não existir"""
    with engine.connect() as conn:
        try:
            # Verificar se a coluna data_fechamento já existe
            result = conn.execute(text("PRAGMA table_info(lotes)"))
            columns = [row[1] for row in result]
            
            if 'data_fechamento' not in columns:
                print("🔄 Adicionando campo 'data_fechamento' à tabela lotes...")
                conn.execute(text("ALTER TABLE lotes ADD COLUMN data_fechamento DATETIME"))
                conn.commit()
                print("✅ Campo 'data_fechamento' adicionado com sucesso!")
            else:
                print("✅ Campo 'data_fechamento' já existe na tabela lotes")
                
        except Exception as e:
            print(f"⚠️ Erro ao migrar: {e}")
            try:
                conn.rollback()
            except:
                pass
            raise


def migrate_change_protocolo_data_atendimento_to_datetime():
    """Muda data_atendimento de DATE para DATETIME"""
    with engine.connect() as conn:
        try:
            # Verificar tipo da coluna
            result = conn.execute(text("PRAGMA table_info(protocolos)"))
            columns = {row[1]: row[2] for row in result}
            
            if 'data_atendimento' in columns:
                current_type = columns['data_atendimento'].upper()
                if 'DATE' in current_type and 'DATETIME' not in current_type:
                    print("🔄 Alterando tipo de 'data_atendimento' de DATE para DATETIME...")
                    # SQLite não suporta ALTER COLUMN diretamente, precisamos criar nova tabela
                    conn.execute(text("""
                        CREATE TABLE protocolos_new (
                            id INTEGER PRIMARY KEY,
                            codigo_barras VARCHAR(100) UNIQUE NOT NULL,
                            numero_protocolo VARCHAR(100),
                            data_atendimento DATETIME,
                            cliente_paciente VARCHAR(200),
                            observacoes TEXT,
                            lote_id INTEGER NOT NULL,
                            data_cadastro DATETIME DEFAULT CURRENT_TIMESTAMP,
                            usuario_cadastro_id INTEGER NOT NULL,
                            FOREIGN KEY(lote_id) REFERENCES lotes(id),
                            FOREIGN KEY(usuario_cadastro_id) REFERENCES usuarios(id)
                        )
                    """))
                    conn.commit()
                    
                    # Copiar dados, convertendo DATE para DATETIME
                    conn.execute(text("""
                        INSERT INTO protocolos_new 
                        SELECT id, codigo_barras, numero_protocolo,
                               CASE 
                                   WHEN data_atendimento IS NOT NULL 
                                   THEN datetime(data_atendimento || ' 00:00:00')
                                   ELSE NULL
                               END as data_atendimento,
                               cliente_paciente, observacoes, lote_id,
                               data_cadastro, usuario_cadastro_id
                        FROM protocolos
                    """))
                    conn.commit()
                    
                    # Dropar tabela antiga e renomear nova
                    conn.execute(text("DROP TABLE protocolos"))
                    conn.commit()
                    conn.execute(text("ALTER TABLE protocolos_new RENAME TO protocolos"))
                    conn.commit()
                    
                    # Recriar índices
                    try:
                        conn.execute(text("CREATE INDEX IF NOT EXISTS ix_protocolos_codigo_barras ON protocolos(codigo_barras)"))
                        conn.execute(text("CREATE INDEX IF NOT EXISTS ix_protocolos_numero_protocolo ON protocolos(numero_protocolo)"))
                        conn.commit()
                    except:
                        pass
                    
                    print("✅ Campo 'data_atendimento' alterado para DATETIME com sucesso!")
                else:
                    print("✅ Campo 'data_atendimento' já é DATETIME")
            else:
                print("⚠️ Campo 'data_atendimento' não encontrado")
                
        except Exception as e:
            print(f"⚠️ Erro ao migrar: {e}")
            try:
                conn.rollback()
            except:
                pass
            # Não levantar erro para não bloquear inicialização


def migrate_remove_unique_codigo_barras():
    """Remove constraint UNIQUE do campo codigo_barras para permitir duplicatas"""
    with engine.connect() as conn:
        try:
            # Verificar se existe índice único em codigo_barras
            result = conn.execute(text("SELECT name FROM sqlite_master WHERE type='index' AND tbl_name='protocolos'"))
            indices = [row[0] for row in result]
            
            # Buscar índices únicos relacionados a codigo_barras
            indices_para_remover = []
            for idx_name in indices:
                if 'codigo_barras' in idx_name.lower() or idx_name.startswith('ix_protocolos_codigo_barras'):
                    # Verificar se é único
                    idx_info = conn.execute(text(f"PRAGMA index_info('{idx_name}')")).fetchall()
                    if idx_info:
                        # Verificar se é unique
                        idx_list = conn.execute(text(f"PRAGMA index_list('protocolos')")).fetchall()
                        for idx_row in idx_list:
                            if idx_row[1] == idx_name and idx_row[2] == 1:  # unique = 1
                                indices_para_remover.append(idx_name)
                                break
            
            # Remover índices únicos encontrados
            for idx_name in indices_para_remover:
                try:
                    print(f"🔄 Removendo índice único '{idx_name}' do campo codigo_barras...")
                    conn.execute(text(f"DROP INDEX IF EXISTS {idx_name}"))
                    conn.commit()
                except Exception as e:
                    print(f"⚠️ Erro ao remover índice {idx_name}: {e}")
            
            # Recriar índice não único se necessário
            try:
                # Verificar se já existe índice não único
                if 'ix_protocolos_codigo_barras' not in indices or 'ix_protocolos_codigo_barras' in indices_para_remover:
                    conn.execute(text("CREATE INDEX IF NOT EXISTS ix_protocolos_codigo_barras ON protocolos(codigo_barras)"))
                    conn.commit()
                    print("✅ Índice não único recriado em codigo_barras")
            except Exception as e:
                print(f"⚠️ Erro ao recriar índice: {e}")
            
            # Se não encontrou índices, a constraint pode estar no schema da tabela
            # SQLite não permite remover UNIQUE diretamente, mas podemos recriar a tabela sem UNIQUE
            # Verificar schema atual
            result = conn.execute(text("SELECT sql FROM sqlite_master WHERE type='table' AND name='protocolos'"))
            schema = result.fetchone()
            if schema and schema[0] and 'UNIQUE' in schema[0].upper() and 'codigo_barras' in schema[0].lower():
                print("🔄 Constraint UNIQUE encontrada no schema da tabela. Recriando tabela sem UNIQUE...")
                # Recriar tabela sem UNIQUE em codigo_barras
                conn.execute(text("""
                    CREATE TABLE protocolos_new (
                        id INTEGER PRIMARY KEY,
                        codigo_barras VARCHAR(100) NOT NULL,
                        numero_protocolo VARCHAR(100),
                        data_atendimento DATETIME,
                        cliente_paciente VARCHAR(200),
                        observacoes TEXT,
                        lote_id INTEGER NOT NULL,
                        data_cadastro DATETIME DEFAULT CURRENT_TIMESTAMP,
                        usuario_cadastro_id INTEGER NOT NULL,
                        FOREIGN KEY(lote_id) REFERENCES lotes(id),
                        FOREIGN KEY(usuario_cadastro_id) REFERENCES usuarios(id)
                    )
                """))
                conn.commit()
                
                # Copiar dados
                conn.execute(text("""
                    INSERT INTO protocolos_new 
                    SELECT id, codigo_barras, numero_protocolo, data_atendimento,
                           cliente_paciente, observacoes, lote_id,
                           data_cadastro, usuario_cadastro_id
                    FROM protocolos
                """))
                conn.commit()
                
                # Dropar tabela antiga e renomear nova
                conn.execute(text("DROP TABLE protocolos"))
                conn.commit()
                conn.execute(text("ALTER TABLE protocolos_new RENAME TO protocolos"))
                conn.commit()
                
                # Recriar índices
                try:
                    conn.execute(text("CREATE INDEX IF NOT EXISTS ix_protocolos_codigo_barras ON protocolos(codigo_barras)"))
                    conn.execute(text("CREATE INDEX IF NOT EXISTS ix_protocolos_numero_protocolo ON protocolos(numero_protocolo)"))
                    conn.commit()
                except:
                    pass
                
                print("✅ Tabela protocolos recriada sem constraint UNIQUE em codigo_barras")
            else:
                print("✅ Constraint UNIQUE já removida ou não existe")
                
        except Exception as e:
            print(f"⚠️ Erro ao migrar: {e}")
            try:
                conn.rollback()
            except:
                pass
            # Não levantar erro para não bloquear inicialização


def migrate_add_descricao_to_lote():
    """Adiciona campo descricao à tabela lotes se não existir"""
    with engine.connect() as conn:
        try:
            # Verificar se a coluna descricao já existe
            result = conn.execute(text("PRAGMA table_info(lotes)"))
            columns = [row[1] for row in result]
            
            if 'descricao' not in columns:
                print("🔄 Adicionando campo 'descricao' à tabela lotes...")
                conn.execute(text("ALTER TABLE lotes ADD COLUMN descricao TEXT"))
                conn.commit()
                print("✅ Campo 'descricao' adicionado com sucesso!")
            else:
                print("✅ Campo 'descricao' já existe na tabela lotes")
                
        except Exception as e:
            print(f"⚠️ Erro ao migrar: {e}")
            try:
                conn.rollback()
            except:
                pass
            # Não levantar erro para não bloquear inicialização
