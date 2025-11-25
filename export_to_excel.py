"""
Export database records to Excel matching the template format
"""

import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from database import Database
import config
import os

class ExcelExporter:
    def __init__(self):
        self.db = Database(config.DATABASE_NAME)
        
        # Excel column headers (matching your template exactly)
        self.headers = [
            'CONTROL NUMBER', 'DOCKETING DATE', 'EFFECTIVE DATE', 'TYPE', 'COUNTY', 
            'COURT', 'INDEX NUMBER', 'AMOUNT', 'DEBTOR NAME', 'DEBTOR FIRST NAME', 
            'DEBTOR LAST NAME', 'DEBTOR STREET ADDRESS', 'DEBTOR ADDRESS 1', 
            'DEBTOR ADDRESS 2', 'DEBTOR CITY', 'DEBTOR STATE', 'DEBTOR ZIP CODE',
            'CREDITOR NAME', 'CREDITOR FIRST NAME', 'CREDITOR LAST NAME', 
            'CREDITOR STREET ADDRESS', 'CREDITOR ADDRESS 1', 'CREDITOR ADDRESS 2',
            'CREDITOR CITY', 'CREDITOR STATE', 'CREDITOR ZIP CODE',
            'CREDITOR ATTORNEY NAME', 'CREDITOR ATTORNEY STREET ADDRESS',
            'CREDITOR ATTORNEY CITY', 'CREDITOR ATTORNEY ZIP CODE',
            'SATISFACTION INFORMATION TYPE', 'SATISFACTION INFORMATION DATE',
            'SATISFACTION INFORMATION SHERIFF\'S EXECUTION', 
            'SATISFACTION INFORMATION OPER ID', 'REMARKS'
        ]
    
    def create_excel(self):
        """Create Excel file from database"""
        print("\n" + "="*60)
        print("📊 EXPORTING TO EXCEL")
        print("="*60)
        
        # Create workbook
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Kings County Data"
        
        # Add headers with formatting
        print("📝 Adding headers...")
        for col_num, header in enumerate(self.headers, 1):
            cell = ws.cell(row=1, column=col_num, value=header)
            cell.font = Font(bold=True, size=11)
            cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
            cell.font = Font(bold=True, color="FFFFFF", size=11)
            cell.alignment = Alignment(horizontal='center', vertical='center')
        
        # Get data from database
        print("📥 Fetching data from database...")
        records = self.db.get_all_judgments()
        print(f"📊 Found {len(records)} records")
        
        # Add data rows
        print("✍️  Writing data to Excel...")
        for row_num, record in enumerate(records, 2):
            for col_num, value in enumerate(record, 1):
                ws.cell(row=row_num, column=col_num, value=value)
            
            # Progress indicator
            if row_num % 100 == 0:
                print(f"   ✅ Wrote {row_num - 1} rows...")
        
        # Auto-adjust column widths
        print("📐 Adjusting column widths...")
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)  # Max width of 50
            ws.column_dimensions[column_letter].width = adjusted_width
        
        # Create exports folder if it doesn't exist
        if not os.path.exists(config.EXPORT_FOLDER):
            os.makedirs(config.EXPORT_FOLDER)
        
        # Save file
        output_path = os.path.join(config.EXPORT_FOLDER, config.EXCEL_FILENAME)
        wb.save(output_path)
        
        print("\n" + "="*60)
        print("✅ EXPORT COMPLETE!")
        print("="*60)
        print(f"📁 File: {output_path}")
        print(f"📊 Rows: {len(records)} (+ 1 header row)")
        print(f"📋 Columns: {len(self.headers)}")
        print("="*60 + "\n")
        
        return output_path
    
    def close(self):
        """Close database connection"""
        self.db.close()

if __name__ == "__main__":
    exporter = ExcelExporter()
    exporter.create_excel()
    exporter.close()