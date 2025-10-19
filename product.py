import requests
from bs4 import BeautifulSoup
import csv
import time
import threading
import tkinter as tk
from tkinter import ttk, messagebox


BASE_URL = "https://books.toscrape.com/catalogue/page-{}.html"
OUTPUT_FILE = "products.csv"



def scrape_page(url):
    """Extracts product info (name, price, rating) from one page."""
    response = requests.get(url)
    soup = BeautifulSoup(response.text, "html.parser")
    products = soup.find_all("article", class_="product_pod")

    product_list = []
    for product in products:
        name = product.h3.a["title"].strip()
        price = product.find("p", class_="price_color").text.strip()
        rating = product.p["class"][1]
        product_list.append({
            "Product Name": name,
            "Price": price,
            "Rating": rating
        })
    return product_list


def scrape_multiple_pages(num_pages, progress_callback):
    """Scrapes multiple pages and updates GUI progress."""
    all_products = []
    for page in range(1, num_pages + 1):
        url = BASE_URL.format(page)
        data = scrape_page(url)
        all_products.extend(data)
        progress_callback(page, num_pages)
        time.sleep(1)
    return all_products


def save_to_csv(data, filename):
    """Saves product data to CSV."""
    if not data:
        return False
    with open(filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)
    return True



class ProductScraperApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🛍️ E-Commerce Product Scraper")
        self.root.geometry("600x400")
        self.root.config(bg="#f0f4f8")

        title = tk.Label(
            root, text="E-Commerce Product Scraper",
            font=("Helvetica", 18, "bold"),
            bg="#f0f4f8", fg="#2c3e50"
        )
        title.pack(pady=10)

        frame = tk.Frame(root, bg="#f0f4f8")
        frame.pack(pady=10)

        tk.Label(frame, text="Enter number of pages:", font=("Arial", 12), bg="#f0f4f8").grid(row=0, column=0, padx=5)
        self.pages_entry = tk.Entry(frame, font=("Arial", 12), width=10)
        self.pages_entry.grid(row=0, column=1, padx=5)
        self.pages_entry.insert(0, "3")

        self.start_btn = tk.Button(
            root, text="Start Scraping", command=self.start_scraping,
            font=("Arial", 12, "bold"), bg="#3498db", fg="white", relief="raised"
        )
        self.start_btn.pack(pady=10)

        self.progress = ttk.Progressbar(root, orient="horizontal", length=400, mode="determinate")
        self.progress.pack(pady=10)

        self.status_label = tk.Label(root, text="", font=("Arial", 11), bg="#f0f4f8", fg="#555")
        self.status_label.pack(pady=5)

        self.output_box = tk.Text(root, height=8, width=70, wrap="word", font=("Consolas", 10))
        self.output_box.pack(padx=10, pady=10)

    
    def start_scraping(self):
        try:
            num_pages = int(self.pages_entry.get())
            if num_pages <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid Input", "Please enter a valid positive number.")
            return

        self.output_box.delete(1.0, tk.END)
        self.status_label.config(text="Starting scrape...")
        self.progress["value"] = 0
        self.start_btn.config(state="disabled")

        threading.Thread(target=self.scrape_thread, args=(num_pages,), daemon=True).start()

    def scrape_thread(self, num_pages):
        """Runs scraping in background thread."""
        def update_progress(page, total):
            percent = int((page / total) * 100)
            self.progress["value"] = percent
            self.status_label.config(text=f"Scraped page {page}/{total}")
            self.root.update_idletasks()

        products = scrape_multiple_pages(num_pages, update_progress)
        success = save_to_csv(products, OUTPUT_FILE)

        if success:
            self.status_label.config(text=f"✅ Completed! Saved to {OUTPUT_FILE}")
            self.output_box.insert(tk.END, f"Extracted {len(products)} products.\n\nSample:\n")
            for p in products[:5]:
                self.output_box.insert(tk.END, f"{p['Product Name']} - {p['Price']} - {p['Rating']}\n")
        else:
            self.status_label.config(text="⚠️ No data found.")
        self.start_btn.config(state="normal")



if __name__ == "__main__":
    root = tk.Tk()
    app = ProductScraperApp(root)
    root.mainloop()
