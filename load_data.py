import psycopg2
import os
import csv
from connection import get_connection


def infer_postgres_type(sample_values):
    """
    Infere tipo do Postgres baseado em amostra de valores
    Retorna VARCHAR como fallback seguro
    """
    # Remove valores vazios/None
    sample_values = [v for v in sample_values if v and v.strip()]
    
    if not sample_values:
        return "TEXT"
    
    # Tenta INTEGER
    try:
        for val in sample_values:
            int(val)
        return "INTEGER"
    except:
        pass
    
    # Tenta NUMERIC (float)
    try:
        for val in sample_values:
            float(val)
        return "NUMERIC"
    except:
        pass
    
    # Tenta TIMESTAMP
    if any(keyword in sample_values[0].lower() for keyword in ['date', 'time', 'timestamp']):
        return "TIMESTAMP"
    
    # Fallback: TEXT
    max_len = max(len(str(v)) for v in sample_values)
    if max_len > 255:
        return "TEXT"
    else:
        return f"VARCHAR({min(max_len * 2, 500)})"  # margem de segurança


def create_table_from_csv(csv_path, table_name, conn, sample_size=100):
    """
    Cria tabela automaticamente baseada no CSV
    
    Args:
        csv_path: caminho do CSV
        table_name: nome da tabela a criar
        conn: conexão psycopg2
        sample_size: quantas linhas usar para inferir tipos
    """
    try:
        cur = conn.cursor()
        
        # Ler header e amostra de dados
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            columns = reader.fieldnames
            
            # Coletar amostra para inferir tipos
            sample_data = {col: [] for col in columns}
            for i, row in enumerate(reader):
                if i >= sample_size:
                    break
                for col in columns:
                    sample_data[col].append(row[col])
        
        # Inferir tipos
        column_definitions = []
        for col in columns:
            pg_type = infer_postgres_type(sample_data[col])
            # Limpar nome da coluna (remover caracteres especiais)
            clean_col = col.lower().replace(' ', '_').replace('-', '_')
            column_definitions.append(f"{clean_col} {pg_type}")
        
        # DROP se existir
        cur.execute(f"DROP TABLE IF EXISTS {table_name} CASCADE")
        
        # CREATE TABLE
        create_sql = f"""
        CREATE TABLE {table_name} (
            {', '.join(column_definitions)}
        )
        """
        
        cur.execute(create_sql)
        conn.commit()
        
        print(f"✓ Tabela {table_name} criada com {len(columns)} colunas")
        cur.close()
        
        return [col.lower().replace(' ', '_').replace('-', '_') for col in columns]
        
    except Exception as e:
        print(f"✗ Erro ao criar tabela {table_name}: {e}")
        conn.rollback()
        return None


def load_csv_to_postgres(csv_path, table_name, columns, conn):
    """
    Carrega CSV usando COPY
    """
    try:
        print(f"Carregando {csv_path} → {table_name}...")
        
        cur = conn.cursor()
        
        with open(csv_path, 'r', encoding='utf-8') as f:
            # Pula o header
            next(f)
            
            # COPY direto
            cur.copy_expert(
                sql=f"""
                COPY {table_name} ({', '.join(columns)})
                FROM STDIN WITH CSV DELIMITER ',' NULL '' QUOTE '"'
                """,
                file=f
            )
        
        conn.commit()
        
        # Contar linhas
        cur.execute(f"SELECT COUNT(*) FROM {table_name}")
        count = cur.fetchone()[0]
        
        print(f"✓ {table_name} carregado ({count:,} linhas)\n")
        cur.close()
        return True
        
    except Exception as e:
        print(f"✗ Erro ao carregar {csv_path}: {e}\n")
        conn.rollback()
        return False


def load_all_csvs_from_folder(data_folder='data', table_prefix=''):
    """
    Carrega TODOS os CSVs de uma pasta automaticamente
    
    Args:
        data_folder: pasta com os CSVs
        table_prefix: prefixo opcional para nomes das tabelas (ex: 'olist_')
    """
    conn = get_connection()
    
    if not conn:
        print("Falha na conexão. Abortando.")
        return
    
    # Listar todos os CSVs
    csv_files = [f for f in os.listdir(data_folder) if f.endswith('.csv')]
    
    if not csv_files:
        print(f"Nenhum CSV encontrado em {data_folder}")
        return
    
    print(f"Encontrados {len(csv_files)} arquivos CSV\n")
    
    success_count = 0
    
    for csv_file in csv_files:
        csv_path = os.path.join(data_folder, csv_file)
        
        # Nome da tabela = nome do arquivo sem .csv
        table_name = table_prefix + csv_file.replace('.csv', '').lower()
        
        print(f"\n{'='*60}")
        print(f"Processando: {csv_file}")
        print(f"{'='*60}")
        
        # 1. Criar tabela automaticamente
        columns = create_table_from_csv(csv_path, table_name, conn)
        
        if not columns:
            continue
        
        # 2. Carregar dados
        if load_csv_to_postgres(csv_path, table_name, columns, conn):
            success_count += 1
    
    conn.close()
    
    print(f"\n{'='*60}")
    print(f"Resumo: {success_count}/{len(csv_files)} tabelas carregadas!")
    print(f"{'='*60}")


def list_tables(conn):
    """Lista todas as tabelas criadas"""
    cur = conn.cursor()
    
    cur.execute("""
        SELECT table_name 
        FROM information_schema.tables 
        WHERE table_schema = 'public'
        ORDER BY table_name
    """)
    
    tables = cur.fetchall()
    
    print("\nTabelas no banco:")
    print("-" * 40)
    for (table,) in tables:
        cur.execute(f"SELECT COUNT(*) FROM {table}")
        count = cur.fetchone()[0]
        print(f"{table:<35} {count:>10,} linhas")
    
    cur.close()