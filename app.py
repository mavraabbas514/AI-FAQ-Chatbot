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

    # Topic-based matching
    topic_keywords = {
        0: ["python", "programming language"],
        1: ["artificial intelligence", "what is ai", "ai"],
        2: ["machine learning", "ml"],
        3: ["natural language processing", "nlp"],
        4: ["flask", "python web framework"],
        5: ["html", "hypertext markup language"],
        6: ["css", "cascading style sheets"],
        7: ["javascript", "js"],
        8: ["github", "git hub"],
        9: ["api", "application programming interface"]
    }

    # Match a specific topic
    for index, keywords in topic_keywords.items():
        for keyword in keywords:
            if keyword in user_question:
                return jsonify({
                    "answer": answers[index]
                })

    # If no supported topic is found
    return jsonify({
        "answer": (
            "Sorry, I don't have an answer for that question. "
            "I can answer questions about Python, AI, Machine Learning, "
            "NLP, Flask, HTML, CSS, JavaScript, GitHub, and APIs."
        )
    })


if __name__ == "__main__":
    app.run(debug=True)