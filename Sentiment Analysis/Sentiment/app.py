from flask import Flask, render_template, request, jsonify
import tweepy
from nltk.sentiment import SentimentIntensityAnalyzer
import re
import matplotlib.pyplot as plt
import base64
from io import BytesIO
import nltk

# Download the VADER lexicon
nltk.download('vader_lexicon')

app = Flask(__name__)

# Twitter API credentials
bearer_token = 'your_bearer_token_her'  # Replace with your actual Bearer Token

# Initialize Tweepy Client for Twitter API v2
client = tweepy.Client(bearer_token=bearer_token)

# Initialize VADER sentiment analyzer
sia = SentimentIntensityAnalyzer()

# Clean text function
def clean_text(text):
    text = re.sub(r'[^a-zA-Z\s]', '', text)
    text = text.lower()
    return text

# Analyze sentiment using VADER
def analyze_sentiment_vader(text):
    sentiment = sia.polarity_scores(text)
    if sentiment['compound'] > 0:
        return 'Positive', 1, 0, 0
    elif sentiment['compound'] < 0:
        return 'Negative', 0, 1, 0
    else:
        return 'Neutral', 0, 0, 1

# Fetch tweets using Twitter API v2
def fetch_tweets(query, count=10):
    tweets = []
    try:
        # Fetch recent tweets matching the query
        response = client.search_recent_tweets(query=query, max_results=count, tweet_fields=['text'])
        if response.data:
            for tweet in response.data:
                tweets.append(tweet.text)
        return tweets
    except Exception as e:
        print("Error fetching tweets:", str(e))
        return []

# Create bar chart for sentiment analysis
def create_bar_chart(positive, negative, neutral):
    labels = ['Positive', 'Negative', 'Neutral']
    counts = [positive, negative, neutral]

    plt.figure(figsize=(8, 6))
    plt.bar(labels, counts, color=['#36A2EB', '#FF6384', '#FFCE56'])
    plt.title('Sentiment Analysis Results')
    plt.xlabel('Sentiment')
    plt.ylabel('Count')
    plt.ylim(0, max(counts) + 5)

    buf = BytesIO()
    plt.savefig(buf, format='png')
    buf.seek(0)
    plt.close()
    return base64.b64encode(buf.getvalue()).decode('utf8')

# Index route
@app.route('/')
def index():
    return render_template('index.html')

# Submit query route
@app.route('/submit_query', methods=['POST'])
def submit_query():
    query = request.json.get('query', '')
    if not query:
        return jsonify({'error': 'No query provided.'}), 400

    try:
        tweets = fetch_tweets(query)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

    if not tweets:
        return jsonify({
            'positive_count': 0,
            'negative_count': 0,
            'neutral_count': 0,
            'chart': None,
            'error': 'No tweets found or an error occurred while fetching tweets.'
        }), 404

    positive_count = 0
    negative_count = 0
    neutral_count = 0

    for tweet in tweets:
        sentiment, pos, neg, neu = analyze_sentiment_vader(tweet)
        positive_count += pos
        negative_count += neg
        neutral_count += neu

    chart = create_bar_chart(positive_count, negative_count, neutral_count)

    return jsonify({
        'positive_count': positive_count,
        'negative_count': negative_count,
        'neutral_count': neutral_count,
        'chart': chart
    })

if __name__ == '__main__':
    app.run(debug=True)
