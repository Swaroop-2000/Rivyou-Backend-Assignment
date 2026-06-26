import psycopg2
from thefuzz import fuzz

def check_logic():
    conn = psycopg2.connect(
        dbname="rivyou",
        user="rivyou_user",
        password="rivyou_password",
        host="localhost",
        port="5432"
    )
    cur = conn.cursor()
    cur.execute("SELECT product_name, product_description, category, tags FROM api_product;")
    rows = cur.fetchall()
    
    query = "smartphone"
    q_lower = query.lower()
    scored = []
    
    for row in rows:
        p_name_raw, p_desc_raw, p_cat_raw, p_tags_raw = row
        p_cat = (p_cat_raw or "").lower()
        p_name = (p_name_raw or "").lower()
        p_desc = (p_desc_raw or "").lower()
        
        # tags could be list or string depending on how it was loaded
        tags_lower = []
        if isinstance(p_tags_raw, list):
            tags_lower = [t.lower() for t in p_tags_raw]
        elif isinstance(p_tags_raw, str):
            import json
            try:
                tags_arr = json.loads(p_tags_raw)
                if isinstance(tags_arr, list):
                    tags_lower = [t.lower() for t in tags_arr]
            except:
                pass

        score = 0.0
        reason = ""
        
        if q_lower in p_cat or fuzz.partial_ratio(q_lower, p_cat) > 85:
            matching_tags = sum(1 for t in tags_lower if q_lower in t)
            score = 0.8 + (min(matching_tags, 10) * 0.01)
            reason = "Category match"
            
        if score > 0:
            scored.append((p_name, score, reason))
            
    print(f"Total matched: {len(scored)}")
    if scored:
        print("First 5 matches:", scored[:5])
        
    cur.close()
    conn.close()

if __name__ == "__main__":
    check_logic()
