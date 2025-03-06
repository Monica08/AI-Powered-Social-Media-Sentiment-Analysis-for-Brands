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
consumer_key = '1meX9yUh9UwSnlapKTmi93RpC'
consumer_secret = '5RHHb2bYZt2JCr6jFjyqsM7S93dlRW8IrmzXyLL77uDxKdTAwn'
access_token = '1897643918222675968-7zZ1cMByuL8gDYJeHWfpUsXf6Mg7r5'
access_token_secret = 'GX6EYu8kVfN2EZRxGJKvW5fh6R3D97K04MxxNpbOqRkuJ'

# Initialize Tweepy
auth = tweepy.OAuthHandler(consumer_key, consumer_secret)
auth.set_access_token(access_token, access_token_secret)
api = tweepy.API(auth, wait_on_rate_limit=True)

# Initialize VADER sentiment analyzer
sia = SentimentIntensityAnalyzer()

# Clean text function
def clean_text(text):
    """Cleans text by removing non-alphabetic characters and converting to lowercase."""
    text = re.sub(r'[^a-zA-Z\s]', '', text)
    text = text.lower()
    return text

# Analyze sentiment using VADER
def analyze_sentiment_vader(text):
    """Analyzes sentiment using VADER and categorizes it into Positive, Negative, or Neutral."""
    sentiment = sia.polarity_scores(text)
    if sentiment['compound'] > 0:
        return 'Positive', 1, 0, 0
    elif sentiment['compound'] < 0:
        return 'Negative', 0, 1, 0
    else:
        return 'Neutral', 0, 0, 1

# Fetch tweets
def fetch_tweets(query, count=100):
    """Fetches tweets using Tweepy based on the query."""
    tweets = []
    try:
        fetched_tweets = api.search_tweets(q=query, count=count, tweet_mode='extended')
        for tweet in fetched_tweets:
            tweets.append(tweet.full_text)
        return tweets
    except tweepy.TweepError as e:
        print("Error fetching tweets: " + str(e))
        return []

# Create bar chart for sentiment analysis
def create_bar_chart(positive, negative, neutral):
    """Creates a bar chart for the sentiment analysis results."""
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
    """Renders the main index page."""
    return render_template('index.html')

# Submit query route
@app.route('/submit_query', methods=['POST'])
def submit_query():
    """Handles the query submission and performs sentiment analysis."""
    query = request.json['query']
    tweets = fetch_tweets(query)

    if not tweets:
        return jsonify({
            'positive_count': 0,
            'negative_count': 0,
            'neutral_count': 0,
            'chart': None,
            'error': 'No tweets found or an error occurred while fetching tweets.'
        })

    positive_count = 0
    negative_count = 0
    neutral_count = 0

    for tweet in tweets:
        sentiment, pos, neg, neu = analyze_sentiment_vader(tweet)
        positive_count += pos
        negative_count += neg
        neutral_count += neu

    # Create bar chart
    chart = create_bar_chart(positive_count, negative_count, neutral_count)

    return jsonify({
        'positive_count': positive_count,
        'negative_count': negative_count,
        'neutral_count': neutral_count,
        'chart': chart
    })

if __name__ == '__main__':
    app.run(debug=True)