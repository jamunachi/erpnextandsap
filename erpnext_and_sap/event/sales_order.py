import frappe
import requests

@frappe.whitelist()
def push_sales_order_to_sap(doc, method):
    """
    Push ERPNext Sales Order to SAP
    """
    try:
        # Prepare Rows (items)
        rows = []
        for item in doc.items:
            rows.append({
                "ItemCode": item.item_code,
                "Description": item.item_name,
                "Quantity": float(item.qty),
                "UnitPrice": float(item.rate),
                "TaxCode": item.get("tax_code") or "",  
                "WhsCode": item.warehouse or "",
                "UomName": (item.uom or "").upper(),
                "DiscountPercent": float(item.discount_percentage or 0)
            })

        payload = {
            "CardCode": doc.customer,                        
            "CardName": doc.customer_name,                   
            "PostingDate": str(doc.transaction_date),       
            "DocDueDate": str(doc.delivery_date),           
            "DocDate": str(doc.transaction_date),           
            "NumAtCard": doc.name,              
            "Rows": rows
        }

        url = "http://103.167.223.117:85/AnaLakshmi/CreateSalesOrder"
        params = {"DBName": "ANNLAXMI_TEST_V1"}
        headers = {"Content-Type": "application/json"}

        response = requests.post(url, params=params, json=payload, headers=headers, timeout=120)

        if response.status_code != 200:
            frappe.throw(f"SAP API Error {response.status_code}: {response.text}")

        result = response.json()
        
    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "SAP Sales Order API Error")
        frappe.throw(f"Error while sending Sales Order {doc.name} to SAP: {str(e)}")
