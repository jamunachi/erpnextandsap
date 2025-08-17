import frappe
import requests

import frappe
import requests

@frappe.whitelist()
def sync_warehouses_from_sap():
    try:
        url = "http://103.167.223.117:85/AnaLakshmi/MGetWarehouseDetails?DBName=ANNLAXMI_TEST_V1"
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()

        if not data or "Warehouses" not in data[0]:
            frappe.throw("Invalid API response")

        warehouses = data[0]["Warehouses"]

        for wh in warehouses:
            wh_code = wh.get("WarehouseCode")
            wh_name = wh.get("WarehouseName")

            # Check if already exists
            if not frappe.db.exists("Warehouse", {"warehouse_name": wh_name}):
                doc = frappe.get_doc({
                    "doctype": "Warehouse",
                    "warehouse_name": wh_name,
                    # "warehouse_code": wh_code,
                    "company": frappe.defaults.get_user_default("Company"),  # or set fixed company
                    "is_group": 0
                })
                doc.insert(ignore_permissions=True)
    
    except Exception as e:
        frappe.log_error(message=frappe.get_traceback(), title="Warehouse Sync Error")
        return str(e)


@frappe.whitelist()
def sync_item_from_sap():
    try:
        url = "http://103.167.223.117:85/AnaLakshmi/MGetItems?DBName=ANNLAXMI_TEST_V1"
        response = requests.get(url, timeout=60)
        response.raise_for_status()  # raise if status != 200
        data = response.json()

        if not data or "Items" not in data[0]:
            frappe.log_error("Invalid API response format", "Item Sync Script")
            return

        for item in  data[0]["Items"]:
            item_code = item.get("ItemCode")
            if not item_code:
                continue

            if not frappe.db.exists("Item Group", item.get("ItemGroup")):
                ig_doc = frappe.get_doc({
                "doctype": "Item Group",
                "item_group_name": item.get("ItemGroup")
                })
                ig_doc.insert(ignore_permissions=True)

            if not frappe.db.exists("UOM", item.get("StockUOM")):
                ig_doc = frappe.get_doc({
                "doctype": "UOM",
                "uom_name": item.get("StockUOM"),
                "enabled": 1,
                })
                ig_doc.insert(ignore_permissions=True)

            if frappe.db.exists("Item", {"item_code": item_code}):
                continue

            doc = frappe.get_doc({
                "doctype": "Item",
                "item_code": item_code,
                "item_name": item.get("ItemName"),
                "item_group": item.get("ItemGroup") or "All Item Groups",
                "custom_main_group_catagory": item.get("MainGroup"),
                "custom_item_varity": item.get("Variety"),
                "custom_item_quality": item.get("Quality"),
                "custom_item_packegeing_size": item.get("PackagingSize"),
                "stock_uom": item.get("SalesUOM"),
                "sales_uom": item.get("SalesUOM"),
                "gst_hsn_code": "15180011",
                "custom_default_warehouse": item.get("DefaultWarehouse"),
                "custom_defult_bin_location": item.get("DefaultBinLocation"),
                "custom_price_list_no": item.get("PriceListNo"),
                "barcode": item.get("Barcode"),
                "min_order_qty": item.get("MinOrderQty"),
                "disabled": 0 if item.get("Disabled") == "N" else 1,
                "description": item.get("Description"),
                "custom_icon_image": item.get("IconImage"),
                "custom_file_attchment": item.get("FileAttachment")
            })
            doc.insert(ignore_permissions=True)
            
    except Exception as e:
        # log short title + full traceback separately
        frappe.log_error(
            message=frappe.get_traceback(),
            title=f"Item Sync Failed: {str(e)[:120]}"
        )

@frappe.whitelist()
def sync_item_price_list_from_sap():
    """
    Fetches item data from SAP and updates or creates items in ERPNext.

    """
    api_url = "http://103.167.223.117:85/AnaLakshmi/MGetPriceList?DBName=ANNLAXMI_TEST_V1"

    try:
        response = requests.get(api_url, timeout=30)
        response.raise_for_status()
        data = response.json()

        for pl in data[0]["PriceLists"]:
            price_list_name = pl.get("PriceListName")
            currency = pl.get("Currency") or "INR"
    
            if not price_list_name:
                continue

            if not frappe.db.exists("Price List",price_list_name):
                pr_doc = frappe.get_doc({
                    "doctype": "Price List",
                    "price_list_name": price_list_name,
                    "currency": currency,
                    "enabled": 1,
                    "selling": 1,
                    "buying": 1,
                })
                pr_doc.insert(ignore_permissions=True)

    except requests.exceptions.RequestException as e:
        frappe.log_error(f"API Request failed: {str(e)}", "Price List Sync Script")
