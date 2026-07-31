from flask import Flask, render_template, request, jsonify
import json
import spacy
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

app = Flask(__name__)

# Load spaCy model
nlp = spacy.load("en_core_web_sm")


# -----------------------------
# Text preprocessing
# -----------------------------
def preprocess(text):
    doc = nlp(text.lower())

    tokens = []

    for token in doc:
        if not token.is_stop and not token.is_punct:
            tokens.append(token.lemma_)

    return " ".join(tokens)


# -----------------------------
# Load FAQ data
# -----------------------------
with open("data/faqs.json", "r", encoding="utf-8") as file:
    faqs = json.load(file)

questions = [preprocess(faq["question"]) for faq in faqs]
answers = [faq["answer"] for faq in faqs]

vectorizer = TfidfVectorizer(ngram_range=(1, 2))
question_vectors = vectorizer.fit_transform(questions)


# -----------------------------
# Home Page
# -----------------------------
@app.route("/")
def home():
    return render_template("index.html")


# -----------------------------
# Chatbot API
# -----------------------------
@app.route("/ask", methods=["POST"])
def ask():

    data = request.get_json()

    user_question = data.get("question", "").strip()

    if user_question == "":
        return jsonify({
            "answer": "Please ask me a question."
        })

    original_question = user_question.lower()

    # -----------------------------
    # Handle common abbreviations
    # -----------------------------
    if "nlp" in original_question:
        return jsonify({"answer": answers[3]})

    if "natural language processing" in original_question:
        return jsonify({"answer": answers[3]})

    if "machine learning" in original_question:
        return jsonify({"answer": answers[2]})

    if " ml " in f" {original_question} ":
        return jsonify({"answer": answers[2]})

    if "artificial intelligence" in original_question:
        return jsonify({"answer": answers[1]})

    if " ai " in f" {original_question} ":
        return jsonify({"answer": answers[1]})

    # -----------------------------
    # NLP preprocessing
    # -----------------------------
    processed_question = preprocess(user_question)

    user_vector = vectorizer.transform([processed_question])

    similarity_scores = cosine_similarity(
        user_vector,
        question_vectors
    )

    best_match_index = similarity_scores.argmax()
    best_score = similarity_scores[0][best_match_index]

    print("Question:", user_question)
    print("Best Match:", faqs[best_match_index]["question"])
    print("Similarity:", best_score)

    # Reject weak matches
    if best_score < 0.35:
        return jsonify({
            "answer": "Sorry, I don't have an answer for that question. Please ask about Python, AI, Machine Learning, NLP, Flask, HTML, CSS, JavaScript, GitHub or APIs."
        })

    return jsonify({
        "answer": answers[best_match_index]
    })


# -----------------------------
# Run Flask
# -----------------------------
if __name__ == "__main__":
    app.run(debug=True)