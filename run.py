"""
Main script to run the complete scraping and export process
"""

from scraper import KingsCountyScraper
from export_to_excel import ExcelExporter
import config

def main():
    print("\n" + "="*60)
    print("🏛️  KINGS COUNTY JDLS SCRAPER")
    print("="*60)
    print(f"📅 Date Range: {config.START_DATE} to {config.END_DATE}")
    print(f"💾 Database: {config.DATABASE_NAME}")
    print(f"📊 Export File: {config.EXCEL_FILENAME}")
    print("="*60 + "\n")
    
    # Step 1: Scrape data
    print("STEP 1: SCRAPING DATA FROM WEBSITE")
    print("-" * 60)
    scraper = KingsCountyScraper()
    scraper.run()
    
    # Step 2: Export to Excel
    print("\nSTEP 2: EXPORTING TO EXCEL")
    print("-" * 60)
    exporter = ExcelExporter()
    excel_path = exporter.create_excel()
    exporter.close()
    
    print("\n" + "="*60)
    print("🎉 ALL DONE!")
    print("="*60)
    print(f"✅ Your Excel file is ready: {excel_path}")
    print("="*60 + "\n")

if __name__ == "__main__":
    main()