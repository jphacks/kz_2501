#Flaskライブラリ
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

# 感情分析用のライブラリ
from deep_translator import GoogleTranslator
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

# Firebase用のライブラリ
import firebase_admin
from firebase_admin import credentials, firestore

# その他
import os
import json
from datetime import datetime
import random # ★ random の import をファイルの先頭に移動

# --- 1. Flaskアプリの初期化 ---
app = Flask(__name__)
CORS(app)


# --- 2. Firebaseの初期化 ---
# 環境変数 `firebase_API_Key` にサービスアカウントの JSON 全体が入っている場合はそれを優先して使用します。
_FALLBACK_KEY_PATH = 'serviceAccountKey.json'

def _init_firebase():
    sa_json = os.environ.get('firebase_API_Key')
    if sa_json:
        try:
            sa_dict = json.loads(sa_json)
            cred = credentials.Certificate(sa_dict)
            if not firebase_admin._apps:
                firebase_admin.initialize_app(cred)
            print("Firebase を環境変数から初期化しました。")
            return firestore.client()
        except Exception as e:
            print(f"環境変数からの Firebase 初期化に失敗しました: {e}")

    # フォールバック: ファイルから読み込み
    try:
        cred = credentials.Certificate(_FALLBACK_KEY_PATH)
        if not firebase_admin._apps:
            firebase_admin.initialize_app(cred)
        print(f"Firebase をローカルファイル '{_FALLBACK_KEY_PATH}' から初期化しました。")
        return firestore.client()
    except FileNotFoundError:
        print(f"エラー: 秘密鍵ファイル '{_FALLBACK_KEY_PATH}' が見つかりません。")
        return None
    except Exception as e:
        print(f"Firebaseの初期化中に予期せぬエラーが発生しました: {e}")
        return None


db = _init_firebase()

# --- 3. Webページに遷移しますよ ---
@app.route('/')
def server_index():
    return send_from_directory('.', 'index.html')

# --- 4. APIエンドポイントの作成 (テキスト分析・保存) ---
@app.route('/analyze', methods=['POST'])
def analyze_and_save():
    if db is None:
        return jsonify({'error': 'サーバーでFirebaseの初期化に失敗しています。'}), 500

    data = request.get_json()
    if not data or 'text' not in data:
        return jsonify({'error': 'リクエストにtextフィールドが含まれていません。'}), 400

    japanese_text = data['text']

    try:
        analyzer = SentimentIntensityAnalyzer()
        translated_text = GoogleTranslator(source='ja', target='en').translate(japanese_text)
        sentiment_scores = analyzer.polarity_scores(translated_text)
        data_to_save = {
            'original_text': japanese_text,
            'translated_text': translated_text,
            'scores': sentiment_scores,
            'created_at': firestore.SERVER_TIMESTAMP
        }
        doc_ref = db.collection('sentiments').add(data_to_save)
        doc_id = doc_ref[1].id
        print(f"ドキュメントID: {doc_id} で保存成功")
        
        response_data = data_to_save.copy()
        response_data['created_at'] = datetime.now().isoformat()
        
        return jsonify({
            'message': '分析と保存に成功しました。',
            'document_id': doc_id,
            'data': response_data
        })
    except Exception as e:
        print(f"処理中にエラーが発生しました: {e}")
        return jsonify({'error': f'サーバーでエラーが発生しました: {str(e)}'}), 500

# ★★★ ここに移動 ★★★
# --- 5. データベースからテキストを取得するAPIエンドポイント ---
@app.route('/get_texts', methods=['GET'])
def get_texts():
    if db is None:
        return jsonify({'error': 'サーバーでFirebaseの初期化に失敗しています。'}), 500

    try:
        docs_stream = db.collection('sentiments').stream()
        docs = list(docs_stream)

        if not docs:
            return jsonify([])

        num_to_select = min(5, len(docs))
        random_docs = random.sample(docs, num_to_select)
        
        original_texts = []
        for doc in random_docs:
            data = doc.to_dict()
            if 'original_text' in data:
                original_texts.append(data['original_text'])
        
        return jsonify(original_texts)
    except Exception as e:
        print(f"テキスト取得中にエラーが発生しました: {e}")
        return jsonify({'error': f'サーバーでテキスト取得エラーが発生しました: {str(e)}'}), 500


# --- 6. サーバーの起動 (必ずファイルの最後に置く) ---
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
