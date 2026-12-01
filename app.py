import re
from collections import Counter

from flask import Flask, jsonify, render_template, request

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 1024 * 1024

STOP_WORDS = set('a an and are as at be been being but by can could did do does for from had has have he her hers him his how i if in into is it its may might more most my no not of on or our out over she should so some than that the their them then there these they this those through to under up us was we were what when where which while who why will with would you your'.split())
WORD_RE = re.compile(r"[A-Za-z]+(?:['’-][A-Za-z]+)*")


def words(text):
    return [word.lower() for word in WORD_RE.findall(text)]


def generate_notes(text):
    # Newlines also separate notes and list items that lack sentence punctuation.
    sentences = [re.sub(r'^\s*(?:[-*•]|\d+[.)])\s*', '', part).strip()
                 for part in re.split(r'(?<=[.!?])\s+|\n+', text.strip())]
    sentences = [sentence for sentence in sentences if len(words(sentence)) >= 3]
    content_words = [word for word in words(text) if word not in STOP_WORDS and len(word) > 2]
    if not sentences or not content_words:
        return None
    frequencies = Counter(content_words)
    maximum = max(frequencies.values())
    scores = []
    for index, sentence in enumerate(sentences):
        meaningful = [word for word in words(sentence) if word in frequencies]
        score = sum(frequencies[word] / maximum for word in meaningful) / (len(meaningful) ** 0.5 or 1)
        scores.append((score, index, sentence))
    ranked = sorted(scores, key=lambda item: (-item[0], item[1]))
    summary_count = min(3, max(1, (len(sentences) + 3) // 4))
    summary = ' '.join(item[2] for item in sorted(ranked[:summary_count], key=lambda item: item[1]))
    key_points = [item[2] for item in ranked[:8]]
    keywords = [word for word, _ in frequencies.most_common(10)]
    questions = []
    # Use each sentence at most once; prefer a distinct keyword for every blank.
    used_words = set()
    for _, _, sentence in ranked:
        candidates = sorted(set(words(sentence)) & frequencies.keys(), key=lambda word: (-frequencies[word], word))
        answer = next((word for word in candidates if word not in used_words), None)
        if not answer:
            continue
        match = re.search(r'(?<![\w])' + re.escape(answer) + r'(?![\w])', sentence, re.IGNORECASE)
        if match:
            questions.append({'question': sentence[:match.start()] + '__________' + sentence[match.end():], 'answer': match.group()})
            used_words.add(answer)
        if len(questions) == 5:
            break
    return {'summary': summary, 'key_points': key_points, 'keywords': keywords, 'questions': questions}


@app.errorhandler(413)
def too_large(_error):
    return jsonify(error='Input is too large. Please use less than 1 MB of text.'), 413


@app.get('/')
def index():
    return render_template('index.html')


@app.post('/generate')
def generate():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not isinstance(data.get('text'), str):
        return jsonify(error='Please provide study material as text.'), 400
    text = data['text'].strip()
    if len(words(text)) < 50:
        return jsonify(error='Please enter at least 50 words of study material.'), 400
    result = generate_notes(text)
    if not result or len(result['key_points']) < 5 or len(result['questions']) < 5:
        return jsonify(error='Please provide at least five clear sentences with distinct meaningful words so we can create notes and quiz questions.'), 400
    return jsonify(result)


if __name__ == '__main__':
    app.run(debug=False)
