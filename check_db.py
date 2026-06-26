import psycopg2

def check_db():
    try:
        conn = psycopg2.connect(
            dbname="rivyou",
            user="rivyou_user",
            password="rivyou_password",
            host="localhost",
            port="5432"
        )
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM api_product;")
        count = cur.fetchone()[0]
        print(f"Total products in DB: {count}")
        
        if count > 0:
            cur.execute("SELECT product_name FROM api_product LIMIT 5;")
            rows = cur.fetchall()
            print("Sample products:", rows)
            
        cur.close()
        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    check_db()
