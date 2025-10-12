import { useState } from 'react';
import './App.css'; // あればApp.cssを読み込む。なければindex.cssだけでOK

function App() {
  // 1. 現在どちらの画面を表示しているかを管理する state ('input' or 'display')
  const [currentView, setCurrentView] = useState('input');

  // 2. テキスト入力欄の中身を管理する state
  const [inputText, setInputText] = useState('');

  // 3. 表示画面に表示する内容を管理する state
  const [postContent, setPostContent] = useState('');

  // 「この内容で投稿する」ボタンが押された時の処理
  const handlePost = () => {
    setPostContent(inputText); // 表示する内容をセット
    setCurrentView('display');   // 表示画面に切り替え
  };

  // 「入力画面に戻る」ボタンが押された時の処理
  const showInputView = () => {
    setInputText('');        // 入力欄をリセット
    setCurrentView('input'); // 入力画面に切り替え
  };

  // returnの中が、実際に画面に表示される内容
  return (
    <div className="app-container">

      {/* ===== 入力画面 ===== */}
      {currentView === 'input' && (
        <div id="input-view">
          <h1>投稿画面</h1>
          <textarea
            value={inputText}
            onChange={(e) => setInputText(e.target.value)}
            placeholder="いまどうしてる？"
            className="input-field"
          />
          
          {/* inputTextに何か入力されている時だけ、投稿ボタンを表示する */}
          {inputText.trim() !== '' && (
            <div id="button-container">
              <button onClick={handlePost} className="dynamic-button">
                この内容で投稿する
              </button>
            </div>
          )}
        </div>
      )}

      {/* ===== 表示画面 ===== */}
      {currentView === 'display' && (
        <div id="display-view">
          <h2>投稿内容</h2>
          <p id="post-content">{postContent}</p>
          <button id="back-button" onClick={showInputView}>
            入力画面に戻る
          </button>
        </div>
      )}

    </div>
  );
}

export default App;