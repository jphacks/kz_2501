//各画面のコンテナ
const inputView = document.getElementById('input-view') as HTMLDivElement;
const displayView = document.getElementById('display-view') as HTMLDivElement;

//入力画面の要素
const textInput = document.getElementById('text-input') as HTMLInputElement;
const buttonContainer = document.getElementById('button-container') as HTMLDivElement;

//表示画面の要素
const postContent = document.getElementById('post-content') as HTMLParagraphElement;
const backButton = document.getElementById('back-button') as HTMLButtonElement;

/*投稿関連関数の定義*/
function handleInput(): void {
    if (!buttonContainer || !textInput) return;

    buttonContainer.innerHTML = ''; //コンテナをクリア
    const inputText = textInput.value;

    if (inputText.trim() !== '') {
        const postButton = document.createElement('button');
        postButton.textContent = 'この内容で投稿する';
        postButton.className = 'dynamic-button';

        //ボタンの処理
        postButton.addEventListener('click', () => {
            showDisplayView(inputText);
        });

        buttonContainer.appendChild(postButton);
    }
}

/*表示画面の関数*/
function showDisplayView(content: string): void {
    if (!postContent || !inputView || !displayView) return;

    //投稿内容を表示
    postContent.textContent = content;

    //表示画面
    inputView.classList.add('hidden');
    displayView.classList.remove('hidden');
}

/*入力画面に戻る*/
function showInputView(): void {
    if (!inputView || !displayView) return;

    //入力画面を見せる
    displayView.classList.add('hidden');
    inputView.classList.remove('hidden');
}

/*イベントの処理 */
if (textInput) {
    textInput.addEventListener('input', handleInput);
}

if (backButton) {
    backButton.addEventListener('click', showInputView);
}