import frappe
import requests
from frappe import _


@frappe.whitelist()
def push_material_request_to_sap(doc, method):
    """
    Push Material Request (with purpose = 'Material Transfer') to SAP Inventory Transfer Draft
    """
    try:
        if doc.material_request_type != "Material Transfer":
            return {"status": "Skipped", "message": "Not a Material Transfer request"}

        lines = []
        for item in doc.items:
            lines.append({
                "ItemCode": item.item_code,
                "Quantity": item.qty
            })

        payload = {
            "PostingDate": str(doc.schedule_date or frappe.utils.today()),
            "DueDate": str(doc.schedule_date or frappe.utils.today()),
            "Comments": f"Material Transfer Request {doc.name} from ERPNext",
            "BinCode": doc.set_warehouse or "", 
            "Lines": lines
        }

        url = "http://103.167.223.117:85/AnaLakshmi/CreateInventoryTransferDraft"
        params = {"DBName": "ANNLAXMI_TEST_V1"}
        headers = {"Content-Type": "application/json"}

        response = requests.post(url, params=params, json=payload, headers=headers, timeout=30)

        if response.status_code != 200:
            frappe.throw(f"SAP API Error {response.status_code}: {response.text}")

        result = response.json()

    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "SAP Material Transfer API Error")
        frappe.throw(f"Error while sending Material Request {material_request_name} to SAP: {str(e)}")
