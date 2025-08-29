import requests
from bs4 import BeautifulSoup
import time
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure

# --- MONGODB SETUP ---
MONGO_URI = "mongodb+srv://yeshwanth:9535012916@cluster0.dap1z8c.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0"
DB_NAME = "flipkart_scraper"
FLIPKART_COLLECTION = "products"
AMAZON_COLLECTION = "amazon_products"

# Categories and their selectors
categories = {
    "1": {
        "name": "Mobiles",
        "url": "https://www.flipkart.com/search?q=mobile&otracker=search&otracker1=search&marketplace=FLIPKART&as-show=on&as=off",
        "container_class": "tUxRFH",
        "name_class": "KzDlHZ",
        "price_class": "Nx9bqj",
        "discount_class": "UkUFwK",
        "link_class": "CGtC98",
        "image_container_class": "_4WELSP"
    },
    "2": {
        "name": "Electronics",
        "url": "https://www.flipkart.com/search?q=Electronics&otracker=search&otracker1=search&marketplace=FLIPKART&as-show=on&as=off",
        "container_class": "slAVV4",
        "name_class": "wjcEIp",
        "price_class": "Nx9bqj",
        "discount_class": "UkUFwK",
        "link_class": "wjcEIp",
        "image_container_class": "_4WELSP"
    },
    "3": {
        "name": "Fashion",
        "url": "https://www.flipkart.com/search?q=Fashion&otracker=search&otracker1=search&marketplace=FLIPKART&as-show=on&as=off",
        "container_class": "_1sdMkc LFEi7Z",
        "name_class": "WKTcLC BwBZTg",
        "price_class": "Nx9bqj",
        "discount_class": "UkUFwK",
        "link_class": "WKTcLC BwBZTg",
        "image_container_class": "gqcSqV YGE0gZ"
    },
    "4": {
        "name": "Kitchen & Home Appliances",
        "url": "https://www.flipkart.com/search?q=kitchen%20and%20home%20appliances&otracker=search&otracker1=search&marketplace=FLIPKART&as-show=on&as=off",
        "container_class": "slAVV4",
        "name_class": "wjcEIp",
        "price_class": "Nx9bqj",
        "discount_class": "UkUFwK",
        "link_class": "VJA3rP",
        "image_container_class": "_4WELSP"
    },
    "5": {
        "name": "Headphones",
        "url": "https://www.flipkart.com/search?q=headphones&otracker=search&otracker1=search&marketplace=FLIPKART&as-show=on&as=off",
        "container_class": "slAVV4",
        "name_class": "wjcEIp",
        "price_class": "Nx9bqj",
        "discount_class": "UkUFwK",
        "link_class": "wjcEIp",
        "image_container_class": "_4WELSP"
    },
    "6": {
        "name": "Watches",
        "url": "https://www.flipkart.com/search?q=watches&otracker=search&otracker1=search&marketplace=FLIPKART&as-show=on&as=off",
        "container_class": "_75nlfW LYgYA3",
        "name_class": "syl9yP",
        "price_class": "Nx9bqj",
        "discount_class": "UkUFwK",
        "link_class": "WKTcLC",
        "image_container_class": "gqcSqV YGE0gZ"
    },
    "7": {
        "name": "Grocery",
        "url": "https://www.flipkart.com/search?q=grocery&otracker=search&otracker1=search&marketplace=FLIPKART&as-show=on&as=off",
        "container_class": "slAVV4",
        "name_class": "wjcEIp",
        "price_class": "Nx9bqj",
        "discount_class": "UkUFwK",
        "link_class": "wjcEIp",
        "image_container_class": "_4WELSP WH5SS-"
    },
    "8": {
        "name": "Beauty and Personal Care",
        "url": "https://www.flipkart.com/search?q=beauty%20and%20personal%20care&otracker=search&otracker1=search&marketplace=FLIPKART&as-show=on&as=off",
        "container_class": "slAVV4",
        "name_class": "wjcEIp",
        "price_class": "Nx9bqj",
        "discount_class": "UkUFwK",
        "link_class": "wjcEIp",
        "image_container_class": "_4WELSP"
    },
    "9": {
        "name": "Food and Health",
        "url": "https://www.flipkart.com/search?q=food%20and%20health&otracker=search&otracker1=search&marketplace=FLIPKART&as-show=on&as=off",
        "container_class": "slAVV4",
        "name_class": "wjcEIp",
        "price_class": "Nx9bqj",
        "discount_class": "UkUFwK",
        "link_class": "wjcEIp",
        "image_container_class": "_4WELSP"
    },
    "10": {
        "name": "Sports",
        "url": "https://www.flipkart.com/search?q=sports&otracker=search&otracker1=search&marketplace=FLIPKART&as-show=on&as=off",
        "container_class": "slAVV4",
        "name_class": "wjcEIp",
        "price_class": "Nx9bqj",
        "discount_class": "UkUFwK",
        "link_class": "wjcEIp",
        "image_container_class": "_4WELSP"
    },
    "11": {
        "name": "Furniture",
        "url": "https://www.flipkart.com/search?q=furniture&otracker=search&otracker1=search&marketplace=FLIPKART&as-show=on&as=off",
        "container_class": "slAVV4",
        "name_class": "wjcEIp",
        "price_class": "Nx9bqj",
        "discount_class": "UkUFwK",
        "link_class": "wjcEIp",
        "image_container_class": "_4WELSP WH5SS-"
    },
    "12": {
        "name": "Home",
        "url": "https://www.flipkart.com/search?q=home&otracker=search&otracker1=search&marketplace=FLIPKART&as-show=on&as=off",
        "container_class": "slAVV4",
        "name_class": "wjcEIp",
        "price_class": "Nx9bqj",
        "discount_class": "UkUFwK",
        "link_class": "wjcEIp",
        "image_container_class": "_4WELSP"
    }
}

amazon_categories = {
    "1": {
        "name": "Mobiles",
        "url": "https://www.amazon.in/s?k=smartphone&ref=nb_sb_noss_2",
        "fallback_urls": [
            "https://www.amazon.in/s?k=mobile+phone",
            "https://www.amazon.in/s?k=android+phone"
        ]
    },
    "2": {
        "name": "Electronics",
        "url": "https://www.amazon.in/s?k=electronics&ref=nb_sb_noss",
        "fallback_urls": [
            "https://www.amazon.in/s?k=gadgets",
            "https://www.amazon.in/s?k=electronic+devices"
        ]
    },
    "3": {
        "name": "Fashion",
        "url": "https://www.amazon.in/s?k=clothing&ref=nb_sb_noss",
        "fallback_urls": [
            "https://www.amazon.in/s?k=fashion",
            "https://www.amazon.in/s?k=apparel"
        ]
    },
    "4": {
        "name": "Home & Kitchen",
        "url": "https://www.amazon.in/s?k=home+kitchen&ref=nb_sb_noss",
        "fallback_urls": [
            "https://www.amazon.in/s?k=kitchen+appliances",
            "https://www.amazon.in/s?k=home+decor"
        ]
    },
    "5": {
        "name": "Headphones",
        "url": "https://www.amazon.in/s?k=headphones&ref=nb_sb_noss",
        "fallback_urls": [
            "https://www.amazon.in/s?k=earphones",
            "https://www.amazon.in/s?k=bluetooth+headphones"
        ]
    },
    "6": {
        "name": "Watches",
        "url": "https://www.amazon.in/s?k=watches&ref=nb_sb_noss",
        "fallback_urls": [
            "https://www.amazon.in/s?k=wrist+watch",
            "https://www.amazon.in/s?k=smart+watch"
        ]
    },
    "7": {
        "name": "Books",
        "url": "https://www.amazon.in/s?k=books&ref=nb_sb_noss",
        "fallback_urls": [
            "https://www.amazon.in/s?k=novels",
            "https://www.amazon.in/s?k=textbooks"
        ]
    },
    "8": {
        "name": "Beauty & Personal Care",
        "url": "https://www.amazon.in/s?k=beauty+products&ref=nb_sb_noss",
        "fallback_urls": [
            "https://www.amazon.in/s?k=cosmetics",
            "https://www.amazon.in/s?k=skincare"
        ]
    },
    "9": {
        "name": "Sports & Health",
        "url": "https://www.amazon.in/s?k=sports+equipment&ref=nb_sb_noss",
        "fallback_urls": [
            "https://www.amazon.in/s?k=fitness",
            "https://www.amazon.in/s?k=health+supplements"
        ]
    },
    "10": {
        "name": "Toys & Games",
        "url": "https://www.amazon.in/s?k=toys&ref=nb_sb_noss",
        "fallback_urls": [
            "https://www.amazon.in/s?k=games",
            "https://www.amazon.in/s?k=kids+toys"
        ]
    }
}

# Headers to mimic a browser
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
}

def scrape_data(choice):
    """Scrapes data for a given category and returns it as a list of dictionaries."""
    if choice not in categories:
        print("Invalid category choice for scraping.")
        return []
    selected = categories[choice]
    url = selected["url"]
    print(f"\nFetching data from {selected['name']} category...")
    response = requests.get(url, headers=headers)
    if response.status_code != 200:
        print(f"Failed to retrieve page! Status: {response.status_code}")
        return []
    soup = BeautifulSoup(response.content, "html.parser")
    products = soup.find_all("div", {"class": selected["container_class"]})
    if not products:
        print("No products found! The 'container_class' may have changed or is incorrect.")
        return []
    scraped_products = []
    print("Extracting product details...")
    for product in products:
        # Logic to find product name (div for Mobiles & Watches, anchor for others)
        if choice in ["1", "6"]:
            name_element = product.find("div", class_=selected["name_class"])
        else:
            name_element = product.find("a", class_=selected["name_class"])
        product_name = name_element.get_text(strip=True) if name_element else "Name not found"
        # Link
        link_element = product.find("a", class_=selected["link_class"])
        link = "https://www.flipkart.com" + link_element["href"] if link_element and link_element.has_attr("href") else "Link not found"
        # Validation Check
        if product_name == "Name not found" or link == "Link not found":
            continue
        # Price & Discount
        price_element = product.find("div", class_=selected["price_class"])
        price = price_element.get_text(strip=True) if price_element else "Price not found"
        discount_element = product.find("div", class_=selected["discount_class"])
        discount = discount_element.get_text(strip=True) if discount_element else "No discount"
        # Image
        image_url = "Image not found"
        image_container = product.find("div", class_=selected["image_container_class"])
        if image_container:
            image_element = image_container.find("img")
            if image_element and image_element.has_attr("src"):
                image_url = image_element["src"]
        scraped_products.append({
            "category": selected["name"],
            "name": product_name,
            "price": price,
            "discount": discount,
            "link": link,
            "image_url": image_url
        })
        time.sleep(0.1)
    print(f"Found {len(scraped_products)} valid products.")
    return scraped_products

# --- AMAZON SCRAPING FUNCTIONS ---
def scrape_amazon_data(choice):
    """Scrapes Amazon data for a given category with multiple fallback strategies."""
    if choice not in amazon_categories:
        print("Invalid Amazon category choice for scraping.")
        return []
    selected = amazon_categories[choice]
    urls_to_try = [selected["url"]] + selected.get("fallback_urls", [])

    print(f"\nFetching Amazon data from {selected['name']} category...")

    # Multiple User-Agent strings to rotate
    user_agents = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/121.0",
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    ]

    scraped_products = []

    for url_index, url in enumerate(urls_to_try):
        if scraped_products:  # If we already found products, don't try other URLs
            break

        print(f"Trying URL {url_index + 1}/{len(urls_to_try)}: {url[:50]}...")

        # Rotate user agent for each attempt
        amazon_headers = {
            "User-Agent": user_agents[url_index % len(user_agents)],
            "Accept-Language": "en-US,en;q=0.9,hi;q=0.8",
            "Accept-Encoding": "gzip, deflate, br",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1",
            "Sec-Fetch-Dest": "document",
            "Sec-Fetch-Mode": "navigate",
            "Sec-Fetch-Site": "none",
            "Cache-Control": "max-age=0"
        }

        try:
            # Add delay before request
            time.sleep(2)

            response = requests.get(url, headers=amazon_headers, timeout=10)
            print(f"Response status: {response.status_code}")

            if response.status_code != 200:
                print(f"Non-200 status code: {response.status_code}")
                continue
            soup = BeautifulSoup(response.content, "html.parser")

            # Multiple container selectors to try
            container_selectors = [
                'div[data-component-type="s-search-result"]',
                '[data-component-type="s-search-result"]',
                '.s-result-item',
                '[data-asin]',
                '.sg-col-inner .s-widget-container',
                '.s-widget-container'
            ]

            products = []
            for selector in container_selectors:
                products = soup.select(selector)
                if products:
                    print(f"Found {len(products)} products with selector: {selector}")
                    break
            if not products:
                print(f"No products found with any selector on attempt {url_index + 1}")
                continue
            print(f"Extracting Amazon product details from {len(products)} items...")

            for product_index, product in enumerate(products[:15]):  # Limit to 15 products
                try:
                    # Product name - multiple selectors to try
                    name_selectors = [
                        'h2.a-size-mini a span',
                        'h2 a span',
                        '.a-size-base.a-link-normal',
                        '.a-size-medium.a-link-normal',
                        '[data-cy="title-recipe-title"]',
                        '.s-size-mini',
                        'h2.s-size-mini a span',
                        'a[href*="/dp/"] span'
                    ]

                    product_name = "Name not found"
                    for selector in name_selectors:
                        name_element = product.select_one(selector)
                        if name_element and name_element.get_text(strip=True):
                            product_name = name_element.get_text(strip=True)
                            break
                    # Link - multiple selectors to try
                    link_selectors = [
                        'h2.a-size-mini a',
                        'h2 a',
                        'a[href*="/dp/"]',
                        '.a-link-normal[href*="/dp/"]'
                    ]

                    link = "Link not found"
                    for selector in link_selectors:
                        link_element = product.select_one(selector)
                        if link_element and link_element.get("href"):
                            href = link_element.get("href")
                            if href.startswith("/"):
                                link = "https://www.amazon.in" + href
                            elif href.startswith("http"):
                                link = href
                            break
                    # Skip if essential data is missing
                    if product_name == "Name not found" or link == "Link not found":
                        continue
                    # Price - multiple selectors
                    price_selectors = [
                        '.a-price-whole',
                        '.a-price .a-offscreen',
                        '.a-price-symbol',
                        '.a-price-range .a-price .a-offscreen',
                        '.a-price-range .a-offscreen'
                    ]

                    price = "Price not available"
                    for selector in price_selectors:
                        price_element = product.select_one(selector)
                        if price_element:
                            price_text = price_element.get_text(strip=True)
                            if price_text and any(char.isdigit() for char in price_text):
                                if not price_text.startswith('₹'):
                                    price = "₹" + price_text.replace(',', '')
                                else:
                                    price = price_text
                                break
                    # Rating
                    rating_selectors = [
                        '.a-icon-alt',
                        '.a-icon-star .a-icon-alt',
                        '[aria-label*="star"]'
                    ]

                    rating = "No rating"
                    for selector in rating_selectors:
                        rating_element = product.select_one(selector)
                        if rating_element:
                            rating_text = rating_element.get_text(strip=True)
                            if "star" in rating_text.lower():
                                rating = rating_text
                                break
                    # Image
                    image_selectors = [
                        '.s-image',
                        'img[src*="images-amazon"]',
                        'img'
                    ]

                    image_url = "Image not found"
                    for selector in image_selectors:
                        image_element = product.select_one(selector)
                        if image_element and image_element.get("src"):
                            src = image_element.get("src")
                            if "amazon" in src or "ssl-images" in src:
                                image_url = src
                                break
                    # Only add products with meaningful data
                    if len(product_name) > 5:  # Ensure we have a real product name
                        scraped_products.append({
                            "platform": "Amazon",
                            "category": selected["name"],
                            "name": product_name[:200],  # Limit name length
                            "price": price,
                            "original_price": "No original price",
                            "discount": "No discount info",
                            "rating": rating,
                            "link": link,
                            "image_url": image_url
                        })

                    # Add small delay between products
                    time.sleep(0.1)

                except Exception as e:
                    print(f"Error processing product {product_index + 1}: {str(e)}")
                    continue

            if scraped_products:
                break  # If we found products, no need to try other URLs

        except Exception as e:
            print(f"Error with URL {url_index + 1}: {str(e)}")
            continue

    print(f"\nSuccessfully scraped {len(scraped_products)} Amazon products!")

    if not scraped_products:
        print("\n❌ Amazon scraping failed. This can happen due to:")
        print("   • Amazon's anti-bot measures")
        print("   • Changed page structure")
        print("   • Network restrictions")
        print("   • Rate limiting")
        print("\n💡 Suggestions:")
        print("   • Try again later")
        print("   • Use a VPN")
        print("   • The Flipkart scraper works perfectly!")

    return scraped_products

def send_to_mongodb(data, collection_name=FLIPKART_COLLECTION):
    """Connects to MongoDB and inserts the scraped data."""
    if not data:
        print("No data to send to MongoDB.")
        return
    print("\nConnecting to MongoDB...")
    try:
        client = MongoClient(MONGO_URI)
        client.admin.command('ping')
        print("✅ MongoDB connection successful!")
    except ConnectionFailure as e:
        print(f"❌ MongoDB connection failed: {e}")
        return
    db = client[DB_NAME]
    collection = db[collection_name]
    print(f"Inserting {len(data)} documents into '{collection_name}' collection...")
    try:
        result = collection.insert_many(data)
        print(f"✅ Successfully inserted {len(result.inserted_ids)} documents.")
    except Exception as e:
        print(f"❌ An error occurred during insertion: {e}")
    finally:
        client.close()
        print("MongoDB connection closed.")

def clear_database(collection_name=FLIPKART_COLLECTION):
    """Connects to MongoDB and clears the specified collection after confirmation."""
    print("\n⚠️ WARNING: This will delete ALL documents from the collection.")
    confirm = input(f"Are you sure you want to clear the '{collection_name}' collection? (y/n): ").lower().strip()

    if confirm != 'y':
        print("❌ Operation cancelled.")
        return

    print("\nConnecting to MongoDB...")
    try:
        client = MongoClient(MONGO_URI)
        client.admin.command('ping')
        print("✅ MongoDB connection successful!")
    except ConnectionFailure as e:
        print(f"❌ MongoDB connection failed: {e}")
        return

    db = client[DB_NAME]
    collection = db[collection_name]

    try:
        print(f"Clearing collection '{collection_name}'...")
        result = collection.delete_many({})
        print(f"✅ Successfully deleted {result.deleted_count} documents.")
    except Exception as e:
        print(f"❌ An error occurred while clearing the collection: {e}")
    finally:
        client.close()
        print("MongoDB connection closed.")

# --- MAIN SCRIPT ---
if __name__ == "__main__":
    print("\n" + "="*60)
    print("   🛒 MULTI-PLATFORM SCRAPER - FLIPKART & AMAZON 🛒")
    print("="*60)
    print("\n📋 FLIPKART SCRAPING OPTIONS:")
    print("1. Scrape Flipkart Mobiles (and print)")
    print("2. Scrape Flipkart Electronics (and print)")
    print("3. Scrape Flipkart Fashion (and print)")
    print("4. Scrape Flipkart Kitchen & Home Appliances (and print)")
    print("5. Scrape Flipkart Headphones (and print)")
    print("6. Scrape Flipkart Watches (and print)")
    print("7. Scrape Flipkart Grocery (and print)")
    print("8. Scrape Flipkart Beauty and Personal Care (and print)")
    print("9. Scrape Flipkart Food and Health (and print)")
    print("10. Scrape Flipkart Sports (and print)")
    print("11. Scrape Flipkart Furniture (and print)")
    print("12. Scrape Flipkart Home (and print)")

    print("\n🚀 AMAZON SCRAPING OPTIONS:")
    print("15. Scrape Amazon Mobiles (and print)")
    print("16. Scrape Amazon Electronics (and print)")
    print("17. Scrape Amazon Fashion (and print)")
    print("18. Scrape Amazon Home & Kitchen (and print)")
    print("19. Scrape Amazon Headphones (and print)")
    print("20. Scrape Amazon Watches (and print)")
    print("21. Scrape Amazon Grocery (and print)")
    print("22. Scrape Amazon Beauty & Personal Care (and print)")
    print("23. Scrape Amazon Sports & Health (and print)")
    print("24. Scrape Amazon Books (and print)")

    print("\n💾 DATABASE OPTIONS:")
    print("25. Scrape Flipkart & Send to MongoDB")
    print("26. Scrape Amazon & Send to MongoDB")
    print("27. Clear Flipkart Database")
    print("28. Clear Amazon Database")
    print("29. Clear ALL Databases")

    main_choice = input("\nEnter your choice (1-29): ").strip()
    # Flipkart scraping options (1-12)
    if main_choice in ["1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12"]:
        product_data = scrape_data(main_choice)
        if product_data:
            print(f"\n🔥 Hot Deals from Flipkart {categories[main_choice]['name']} 🔥\n")
            for i, item in enumerate(product_data, 1):
                print(f"{i}. {item['name']}\n   - Price: {item['price']} ({item['discount']})\n   - Image: {item['image_url']}\n   - Link: {item['link']}\n")

    # Amazon scraping options (15-24)
    elif main_choice in ["15", "16", "17", "18", "19", "20", "21", "22", "23", "24"]:
        amazon_choice = str(int(main_choice) - 14)  # Convert to Amazon category numbers
        product_data = scrape_amazon_data(amazon_choice)
        if product_data:
            print(f"\n🚀 Hot Deals from Amazon {amazon_categories[amazon_choice]['name']} 🚀\n")
            for i, item in enumerate(product_data, 1):
                print(f"{i}. {item['name']}")
                print(f"   - Price: {item['price']} (Original: {item['original_price']})")
                print(f"   - Discount: {item['discount']}")
                print(f"   - Rating: {item['rating']}")
                print(f"   - Image: {item['image_url']}")
                print(f"   - Link: {item['link']}\n")

    # Flipkart database option
    elif main_choice == "25":
        print("\nWhich Flipkart category do you want to scrape and send to the database?")
        print("1. Mobiles")
        print("2. Electronics")
        print("3. Fashion")
        print("4. Kitchen & Home Appliances")
        print("5. Headphones")
        print("6. Watches")
        print("7. Grocery")
        print("8. Beauty and Personal Care")
        print("9. Food and Health")
        print("10. Sports")
        print("11. Furniture")
        print("12. Home")
        category_to_scrape = input("Enter category choice (1-12): ").strip()

        if category_to_scrape in categories:
            product_data = scrape_data(category_to_scrape)
            send_to_mongodb(product_data, FLIPKART_COLLECTION)
        else:
            print("Invalid category choice!")

    # Amazon database option
    elif main_choice == "26":
        print("\nWhich Amazon category do you want to scrape and send to the database?")
        print("1. Mobiles")
        print("2. Electronics")
        print("3. Fashion")
        print("4. Home & Kitchen")
        print("5. Headphones")
        print("6. Watches")
        print("7. Grocery")
        print("8. Beauty & Personal Care")
        print("9. Sports & Health")
        print("10. Books")
        category_to_scrape = input("Enter category choice (1-10): ").strip()

        if category_to_scrape in amazon_categories:
            product_data = scrape_amazon_data(category_to_scrape)
            send_to_mongodb(product_data, AMAZON_COLLECTION)
        else:
            print("Invalid category choice!")

    # Clear database options
    elif main_choice == "27":
        clear_database(FLIPKART_COLLECTION)
    elif main_choice == "28":
        clear_database(AMAZON_COLLECTION)
    elif main_choice == "29":
        print("\n⚠️ WARNING: This will clear BOTH Flipkart and Amazon databases!")
        confirm = input("Are you absolutely sure? Type 'DELETE ALL' to confirm: ").strip()
        if confirm == "DELETE ALL":
            clear_database(FLIPKART_COLLECTION)
            clear_database(AMAZON_COLLECTION)
        else:
            print("❌ Operation cancelled.")

    else:
        print("Invalid choice! Please restart and enter a valid option.")
    print("\n✅ Operation complete!")