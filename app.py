import firebase_admin
from firebase_admin import credentials
from firebase_admin import firestore
import time

from googletrans import Translator
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

cred = credentials.Certificate(r"C:\Users\aki-a\KITHackathon2025\feelingdb-firebase-adminsdk-fbsvc-21e7507e6b.json")
firebase_admin.initialize_app(cred)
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
