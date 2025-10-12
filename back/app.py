import firebase_admin
from firebase_admin import credentials
from firebase_admin import firestore
import time
import os
import json

from googletrans import Translator
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

# Firebase 初期化
# 環境変数 `firebase_API_Key` にサービスアカウントの JSON 全体が文字列として入っている場合は
# それを優先して使用します。存在しない場合は従来どおりローカルファイルをフォールバックします。
#
# PowerShell での設定例:
#   $env:firebase_API_Key = Get-Content -Raw 'C:\path\to\serviceAccount.json'
# または短期間セットする場合:
#   $env:firebase_API_Key = '{"type":"service_account", ... }'

_FALLBACK_PATH = r"C:\Users\aki-a\KITHackathon2025\feelingdb-firebase-adminsdk-fbsvc-21e7507e6b.json"

def _init_firebase_from_env_or_file():
    sa_json = os.environ.get('firebase_API_Key')
    if sa_json:
        try:
            sa_dict = json.loads(sa_json)
        except Exception as e:
            print(f"環境変数 'firebase_API_Key' の JSON 解析に失敗しました: {e}")
            sa_dict = None

        if sa_dict:
            try:
                cred = credentials.Certificate(sa_dict)
                firebase_admin.initialize_app(cred)
                print("Firebase を環境変数から初期化しました。")
                return
            except Exception as e:
                print(f"環境変数からの Firebase 初期化に失敗しました: {e}")

    # 環境変数が無いか失敗した場合はローカルファイルを試す
    try:
        cred = credentials.Certificate(_FALLBACK_PATH)
        firebase_admin.initialize_app(cred)
        print(f"Firebase をローカルファイル '{_FALLBACK_PATH}' から初期化しました。")
    except Exception as e:
        print(f"Firebase の初期化に失敗しました（環境変数・ローカル両方とも）: {e}")
        raise


_init_firebase_from_env_or_file()
db = firestore.client()

translator = Translator()
analyzer = SentimentIntensityAnalyzer()

def analyze_register_sentiment(jpn_text_input):
    print(f"===== 処理開始: {jpn_text_input} =====")
    
    try:
        translated_text = translator.translate(jpn_text_input, src='ja',dest='en').text
        sentiment_scores = analyzer.polarity_scores(translated_text)
        register_data = {
            'original_text_jpn': jpn_text_input, 
            'translated_text_en': translated_text,
            'pos_score': sentiment_scores['pos'],
            'neu_score': sentiment_scores['neu'],
            'neg_score': sentiment_scores['neg'],
            'compound_score': sentiment_scores['compound'],
            'timestamp': firestore.SERVER_TIMESTAMP
        }
        
        collection_id = 'sentiment_analysis'
        doc_ref = db.collection(collection_id).add(register_data)
        print(f"登録済み")
        print(f"翻訳後: {translated_text}")
        print(f"スコア: {register_data['compound_score']:.2f}")
        print(f"ドキュメントID: {doc_ref[1].id}")
    
    except Exception as e:
        print(f"エラー")
        print(f"各種設定の再確認が必要．")

text1 = "彼の進め方，あなたはどう思いますか？"
text2 = "こんにちは．"

analyze_register_sentiment(text1)
analyze_register_sentiment(text2)
