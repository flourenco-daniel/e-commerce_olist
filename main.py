from load_data import load_all_csvs_from_folder, list_tables
from connection import get_connection

if __name__ == "__main__":
    # Carregar TODOS os CSVs da pasta 'data' automaticamente
    load_all_csvs_from_folder(data_folder='data')
    
    # Listar tabelas criadas
    conn = get_connection()
    if conn:
        list_tables(conn)
        conn.close()