from services.firebase_instance import get_firestore_client

db = get_firestore_client()

def test_connection():
    try:
        projects = db.collection("projects").stream()
        for doc in projects:
            print(f"{doc.id} => {doc.to_dict()}")
        print("✅ Kết nối Firestore thành công!")
    except Exception as e:
        print("❌ Lỗi kết nối:", e)

if __name__ == "__main__":
    test_connection()
