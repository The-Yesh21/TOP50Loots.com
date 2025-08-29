from flask import Flask, render_template
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure
import re

app = Flask(__name__)

# MongoDB Configuration
MONGO_URI = "mongodb+srv://yeshwanth:9535012916@cluster0.dap1z8c.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0"
DB_NAME = "flipkart_scraper"
FLIPKART_COLLECTION = "products"
AMAZON_COLLECTION = "amazon_products"

def get_mongodb_connection():
    """Create MongoDB connection"""
    try:
        client = MongoClient(MONGO_URI)
        client.admin.command('ping')  # Test connection
        db = client[DB_NAME]
        return client, db
    except ConnectionFailure as e:
        print(f"Failed to connect to MongoDB: {e}")
        return None, None

def fetch_all_deals():
    """Fetch all deals from both Flipkart and Amazon collections"""
    client, db = get_mongodb_connection()
    if db is None:
        return []
    
    all_deals = []
    
    try:
        # Get Flipkart deals
        flipkart_collection = db[FLIPKART_COLLECTION]
        flipkart_deals = list(flipkart_collection.find())
        
        # Add platform identifier and convert ObjectId to string
        for deal in flipkart_deals:
            deal['platform'] = 'Flipkart'
            deal['_id'] = str(deal['_id'])
            all_deals.append(deal)
        
        # Get Amazon deals
        amazon_collection = db[AMAZON_COLLECTION]
        amazon_deals = list(amazon_collection.find())
        
        # Add platform identifier and convert ObjectId to string
        for deal in amazon_deals:
            deal['platform'] = 'Amazon'
            deal['_id'] = str(deal['_id'])
            all_deals.append(deal)
            
        print(f"Retrieved {len(all_deals)} deals from MongoDB")
        
    except Exception as e:
        print(f"Error fetching deals: {e}")
    finally:
        if client is not None:
            client.close()
    
    return all_deals

@app.route('/')
def home():
    """Main route to display all deals"""
    deals = fetch_all_deals()
    return render_template('deals_display.html', deals=deals)

@app.route('/flipkart')
def flipkart_deals():
    """Route to display only Flipkart deals"""
    all_deals = fetch_all_deals()
    flipkart_deals = [deal for deal in all_deals if deal.get('platform') == 'Flipkart']
    return render_template('deals_display.html', deals=flipkart_deals, filter_type='Flipkart')

@app.route('/amazon')
def amazon_deals():
    """Route to display only Amazon deals"""
    all_deals = fetch_all_deals()
    amazon_deals = [deal for deal in all_deals if deal.get('platform') == 'Amazon']
    return render_template('deals_display.html', deals=amazon_deals, filter_type='Amazon')

# Custom Jinja2 filter for regex replacement
def regex_replace(s, pattern, replacement):
    """Custom filter for regex replacement"""
    if s:
        return re.sub(pattern, replacement, str(s))
    return s

# Register the custom filter
app.jinja_env.filters['regex_replace'] = regex_replace

if __name__ == '__main__':
    print("🚀 Starting Deals Viewer Backend...")
    print("📍 Visit: http://localhost:5000 to view all deals")
    print("📍 Visit: http://localhost:5000/flipkart for Flipkart deals")
    print("📍 Visit: http://localhost:5000/amazon for Amazon deals")
    print("-" * 50)
    
    app.run(debug=True, host='0.0.0.0', port=5000)
