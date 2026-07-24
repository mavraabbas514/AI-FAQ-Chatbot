from flask import Flask, render_template, request, jsonify
import json
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

app = Flask(__name__)

# Load FAQ data
with open("data/faqs.json", "r", encoding="utf-8") as file:
    faqs = json.load(file)

# Extract questions and answers
questions = [faq["question"] for faq in faqs]
answers = [faq["answer"] for faq in faqs]

# Convert questions into numerical vectors
vectorizer = TfidfVectorizer()
question_vectors = vectorizer.fit_transform(questions)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/ask", methods=["POST"])
def ask():
    data = request.get_json()
    user_question = data.get("question", "").strip().lower()

    if not user_question:
        return jsonify({
            "answer": "Please ask me a question."
        })

    # Convert the user's question into a TF-IDF vector
    user_vector = vectorizer.transform([user_question])

    # Calculate cosine similarity with all FAQ questions
    similarity_scores = cosine_similarity(
        user_vector,
        question_vectors
    )

    # Find the highest similarity score
    best_match_index = similarity_scores.argmax()
    best_score = similarity_scores[0][best_match_index]

    # Reject unrelated questions
    if best_score < 0.35:
        answer = (
            "Sorry, I don't have an answer for that question. "
            "I can answer questions about Python, AI, Machine Learning, "
            "NLP, Flask, HTML, CSS, JavaScript, GitHub, and APIs."
        )
    else:
        answer = answers[best_match_index]

    return jsonify({
        "answer": answer
    })


if __name__ == "__main__":
    app.run(debug=True)