# -*- coding: utf-8 -*-

# --- 1. ライブラリのインポート ---
import os
import numpy as np
import pandas as pd
from openai import OpenAI
from sklearn.metrics.pairwise import cosine_similarity
import firebase_admin
from firebase_admin import credentials, firestore
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import traceback
from tqdm import tqdm

# --- 2. Flaskアプリと各種クライアントの初期化 ---
app = Flask(__name__, static_folder='.', static_url_path='')
CORS(app)

try:
    print("--- 初期化処理を開始します ---")
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key: raise ValueError("環境変数 'OPENAI_API_KEY' が設定されていません。")
    client = OpenAI(api_key=api_key)
    
    cred = credentials.Certificate('serviceAccountKey.json')
    if not firebase_admin._apps:
        firebase_admin.initialize_app(cred)
    db = firestore.client()
    print("OpenAIおよびFirebaseの初期化に成功しました。")
except Exception as e:
    print(f"【重大なエラー】: 初期化に失敗しました: {e}")
    client = None
    db = None

# --- 3. 共通関数 ---
def get_embedding(text, model="text-embedding-3-small"):
    text = str(text).replace("\n", " ")
    return client.embeddings.create(input=[text], model=model).data[0].embedding

# --- 4. サーバー起動時に全データをメモリにロード ---
all_sentences = []
all_embeddings = []

try:
    print("\n--- 既存データの読み込みを開始します ---")
    df = pd.read_csv("comment_renewed_beta.csv", encoding='cp932', header=None)
    csv_sentences = df[0].dropna().astype(str).tolist()
    print(f"CSVから{len(csv_sentences)}件のEmbedding化を開始...")
    csv_embeddings = [get_embedding(s) for s in tqdm(csv_sentences, desc="CSV Embedding")]
    
    all_sentences.extend(csv_sentences)
    all_embeddings.extend(csv_embeddings)
    print("CSVデータの準備が完了。")

    print(f"\nFirestoreの 'embedding_log' から過去の投稿を読み込みます...")
    docs = db.collection('embedding_log').stream()
    firestore_sentences = []
    firestore_embeddings = []
    for doc in docs:
        data = doc.to_dict()
        if 'sentence' in data and 'embedding' in data:
            firestore_sentences.append(data['sentence'])
            firestore_embeddings.append(data['embedding'])
    
    if firestore_sentences:
        all_sentences.extend(firestore_sentences)
        all_embeddings.extend(firestore_embeddings)
        print(f"Firestoreから{len(firestore_sentences)}件の過去データをメモリにロードしました。")
    else:
        print("過去の投稿データはありませんでした。")

    all_embeddings = np.array(all_embeddings)
except Exception as e:
    print(f"【エラー】: サーバー起動時のデータ準備に失敗しました: {e}")
    all_sentences = []

# --- 5. Webページの表示とAPIのルート定義 ---
@app.route('/')
def serve_index():
    return send_from_directory('.', 'index.html')

@app.route('/analyze', methods=['POST'])
def analyze_and_save():
    global all_sentences, all_embeddings # メモリ上のデータを更新するためにglobalを宣言

    if db is None or client is None or len(all_sentences) == 0:
        return jsonify({'error': "サーバーが正しく初期化されていないか、データがありません。"}), 500
    
    try:
        data = request.get_json()
        user_post = data.get('text')
        
        user_embedding = get_embedding(user_post)
        
        similarities = cosine_similarity([user_embedding], all_embeddings)[0]

        sorted_indices = np.argsort(similarities)[::-1]
        top_matches = []
        for i in sorted_indices[:3]:
            top_matches.append({
                'sentence': all_sentences[i],
                'similarity': float(similarities[i])
            })
        
        result_data_to_save = {
            'original_text': user_post,
            'top_matches': top_matches,
            'created_at': firestore.SERVER_TIMESTAMP
        }
        db.collection('analysis_results').add(result_data_to_save)
        print(" -> 2つ目のテーブル (analysis_results) へ保存完了。")

        log_data_to_save = {
            'sentence': user_post,
            'embedding': user_embedding,
            'created_at': firestore.SERVER_TIMESTAMP
        }
        db.collection('embedding_log').add(log_data_to_save)
        print(" -> 1つ目のテーブル (embedding_log) へ保存完了。")
        
        all_sentences.append(user_post)
        all_embeddings = np.vstack([all_embeddings, user_embedding])
        print(" -> メモリ上のデータセットを更新しました。")

        # 1. 全データに対し、類似度が0.3を超えた件数をカウント
        similar_count = np.sum(similarities > 0.3)

        # 2. カウントした件数が1件以上あれば、その数だけカウンターを一度に増やす
        if similar_count > 0:
            print(f" -> 類似度0.3を超えるデータが{similar_count}件見つかりました。")
            counter_ref = db.collection('app_counters').document('similarity_counter')
            
            counter_ref.set({'count': firestore.Increment(int(similar_count))}, merge=True)
            print(f" -> Firestoreの類似投稿カウンターを+{similar_count}しました。")

            return jsonify({
                'message': f'類似の投稿が{similar_count}件見つかりました！', 
                'is_similar': True,
                'top_matches': top_matches
            })
        
        return jsonify({ 
            'is_similar': False,
            'top_matches': top_matches 
        })

    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': 'サーバー内部でエラーが発生しました。'}), 500

# --- 6. サーバーの起動 ---
if __name__ == '__main__':
    if client and db:
        print(f"\n--- 合計{len(all_sentences)}件のデータでサーバーを起動します ---")
        app.run(host='0.0.0.0', port=5000, debug=True)
    else:
        print("\nクライアントの初期化に失敗したため、サーバーを起動できません。")
