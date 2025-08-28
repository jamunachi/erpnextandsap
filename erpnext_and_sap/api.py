import frappe
import requests
from frappe import _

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

            if not frappe.db.exists("Item Group", item.get("ItemGroupName")):
                ig_doc = frappe.get_doc({
                "doctype": "Item Group",
                "item_group_name": item.get("ItemGroupName")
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
                "item_group": item.get("ItemGroupName") or "All Item Groups",
                "custom_main_group_catagory": item.get("MainGroupValue"),
                "custom_item_varity": item.get("VarietyValue"),
                "custom_item_quality": item.get("QualityValue"),
                "custom_item_packegeing_size": item.get("PackagingValue"),
                "stock_uom": item.get("SalesUOM"),
                "sales_uom": item.get("SalesUOM"),
                "gst_hsn_code":  item.get("ChapterId") or "15180011",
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


@frappe.whitelist(allow_guest=True)
def ErpMaterialRequest():
    frappe.set_user("Administrator")
    material_requests = frappe.db.get_list(
        "Material Request",
        fields=["name"],
        ignore_permissions=True
    )

    response_data = []

    for mr in material_requests:
        doc = frappe.get_doc("Material Request", mr.name)
        doc.flags.ignore_permissions = True  

        payload = {
            "name": doc.name,
            "naming_series": doc.naming_series,
            "transaction_date": str(doc.transaction_date),
            "schedule_date": str(doc.schedule_date),
            "custom_document_date": str(doc.custom_document_date),
            "custom_branch": doc.custom_branch,
            "set_from_warehouse": doc.set_from_warehouse,
            "set_warehouse": doc.set_warehouse,
            "items": []
        }

        for item in doc.items:
            payload["items"].append({
                "item_code": item.item_code,
                "item_name": item.item_name,
                "qty": item.qty,
                "from_warehouse": item.from_warehouse,
                "warehouse": item.warehouse,
                "description": item.description
            })

        response_data.append(payload)

    frappe.response["MaterialRequest"] = response_data 

COUNTRY_MAP = {
    "IN": "India",
    "US": "United States",
    "AE": "United Arab Emirates",
    "UK": "United Kingdom",
    # add more as required
}

STATE_MAP = {
    "GJ": "Gujarat",
    "MH": "Maharashtra",
    "DL": "Delhi",
    "RJ": "Rajasthan",
    "TN": "Tamil Nadu",
    "KA": "Karnataka",
    "UP": "Uttar Pradesh",
    "WB": "West Bengal",
    "KL": "Kerala",
    "PB": "Punjab",
    "HR": "Haryana",
    "BR": "Bihar",
    "MP": "Madhya Pradesh",
    "OR": "Odisha",
    # extend as needed
}

@frappe.whitelist()
def sync_customers_from_sap():
    url = "http://103.167.223.117:85/AnaLakshmi/GetBPDetails"
    params = {"DBName": "ANNLAXMI_TEST_V1"}
    response = requests.get(url, params=params)

    if response.status_code != 200:
        frappe.throw("Failed to fetch customers from API")

    data = response.json()
    customers = data.get("Customers", [])

    for cust in customers:
        try:
            if frappe.db.exists("Customer", {"custom_card_code": cust["CardCode"]}):
                continue

            customer = frappe.get_doc({
                "doctype": "Customer",
                "customer_name": cust["CardName"],
                "custom_card_code": cust["CardCode"],
                "customer_type": "Company" if cust["CardType"] == "C" else "Individual",
                "customer_group": "All Customer Groups",
                "territory": "All Territories",
                "default_currency": cust.get("Currency", "INR"),
                "email_id": cust.get("Email", ""),
                "mobile_no": cust.get("Cellular", ""),
                "disabled": 1 if cust.get("FrozenFor") == "Y" else 0,
                "custom_sales_employee": cust.get("SalesEmployeeCode", ""),
            })
            customer.insert(ignore_permissions=True)

            # ----------------- Addresses -----------------
            for addr in cust.get("Addresses", []):
                try:
                    state_code = addr.get("State")
                    country_code = addr.get("Country")

                    state_name = STATE_MAP.get(state_code, state_code)
                    country_name = COUNTRY_MAP.get(country_code, country_code)

                    address_data = {
                        "doctype": "Address",
                        "address_title": addr["AddressName"],
                        "address_type": "Billing" if addr["AddressType"] == "B" else "Shipping",
                        "address_line1": addr["Street"],
                        "city": addr["City"],
                        "state": state_name,
                        "pincode": addr["ZipCode"],
                        "country": country_name,
                        "gstin": addr.get("GSTRegistrationNo", ""),
                        "links": [{
                            "link_doctype": "Customer",
                            "link_name": customer.name  # use name not CardName
                        }]
                    }

                    try:
                        address = frappe.get_doc(address_data)
                        address.insert(ignore_permissions=True)

                    except frappe.exceptions.ValidationError as e:
                        if "Invalid GSTIN" in str(e):
                            address_data.pop("gstin", None)
                            address = frappe.get_doc(address_data)
                            address.insert(ignore_permissions=True)
                        else:
                            raise

                except Exception as e:
                    frappe.log_error(frappe.get_traceback(), f"Address Creation Failed for {cust['CardCode']}")

            # ----------------- Contacts -----------------
            for con in cust.get("Contacts", []):
                try:
                    contact = frappe.get_doc({
                        "doctype": "Contact",
                        "first_name": con.get("FirstName"),
                        "last_name": con.get("LastName"),
                        "email_id": con.get("Email"),
                        "mobile_no": con.get("Cellular"),
                        "links": [{
                            "link_doctype": "Customer",
                            "link_name": customer.name
                        }]
                    })
                    contact.insert(ignore_permissions=True)

                except Exception as e:
                    frappe.log_error(frappe.get_traceback(), f"Contact Creation Failed for {cust['CardCode']}")

        except Exception as e:
            # If entire customer creation fails, log and move to next
            frappe.log_error(frappe.get_traceback(), f"Customer Creation Failed for {cust.get('CardCode')} - {cust.get('CardName')}")
            continue
                 


@frappe.whitelist(allow_guest=True)
def ErpSalesOrder():
    frappe.set_user("Administrator")
    seles_orders = frappe.db.get_list(
        "Sales Order",
        fields=["name"],
        ignore_permissions=True
    )

    response_data = []

    for so in seles_orders:
        doc = frappe.get_doc("Sales Order", so.name)
        doc.flags.ignore_permissions = True  

        payload = {
            "Document No": doc.name,
            "series": doc.naming_series,
            "transaction_date": str(doc.transaction_date),
            "delivery_date": str(doc.delivery_date),
            "VendorCode": doc.customer,
            "VendorName": doc.customer_name,
            "currency": doc.currency,
            "Satus": doc.status,
            "PostingDate": str(doc.transaction_date),
            # "DocumentDate": str(doc.custom_document_date),
            "branch": doc.branch,
            # "custom_bp_reference_no": doc.custom_bp_reference_no,  
            "due_date": str(doc.delivery_date),  
            "conversion_rate": doc.conversion_rate,
            "rounding": doc.rounding_adjustment,
            "items": [],
            "BillToAddress":[],
            "ShipToAddress": [],
            "PaymentTerms": [],
        }

        for item in doc.items:
            hsn_code = frappe.db.get_value("Item",item.item_code, "gst_hsn_code")
            payload["items"].append({
                "ItemCode": item.item_code,
                "ItemName": item.item_name,
                "ItemDiscription": item.description,
                "Quantity": item.qty,
                "UnitPrice": item.rate,
                "TaxCode": item.item_tax_template,
                "TotalLC": item.amount, 
                "WarehouseCode": item.warehouse,
                "UoMCode": item.uom,
                "HSNCode": hsn_code,
                # "BatchNo": item.batch_no,
                # "SerialNo": item.serial_no,
                "total_before_discount": item.base_net_amount,
                "discount_percentage": item.discount_percentage,
                # "freight": item.freight,
                "tax": item.item_tax_rate,
                "total": item.base_amount,
                "Remark": item.description
            })
        if doc.customer_address:
            address = frappe.get_doc("Address", doc.customer_address)
            address.flags.ignore_permissions = True
            payload["BillToAddress"].append({
                "AddressName": address.address_title,
                "Street": address.address_line1,
                "City": address.city,
                "State": address.state,
                "Country": address.country,
                "Pincode": address.pincode,
                "GSTIN": address.gstin
            })

        if doc.shipping_address_name:
            ShipToAddress = frappe.get_doc("Address", doc.shipping_address_name)
            ShipToAddress.flags.ignore_permissions = True
            payload["ShipToAddress"].append({
                "AddressName": ShipToAddress.address_title,
                "Street": ShipToAddress.address_line1,
                "City": ShipToAddress.city,
                "State": ShipToAddress.state,
                "Country": ShipToAddress.country,
                "Pincode": ShipToAddress.pincode,
                "GSTIN": ShipToAddress.gstin
            })

        for payment_term in doc.payment_schedule:
            payload["PaymentTerms"].append({
                "DueDate": str(payment_term.due_date),
                "PaymentTerm": payment_term.payment_term,
                "Amount": payment_term.payment_amount,
                "Description": payment_term.description,
                "invoice_portion": payment_term.invoice_portion
            }) 

        response_data.append(payload)        
       
    frappe.response["SalesOrder"] = response_data


@frappe.whitelist(allow_guest=True)
def ErpDeliveryNote():
    frappe.set_user("Administrator")
    delivery_notes = frappe.db.get_list(
        "Delivery Note",
        fields=["name"],
        ignore_permissions=True
    )

    response_data = []

    for dn in delivery_notes:
        doc = frappe.get_doc("Delivery Note", dn.name)
        doc.flags.ignore_permissions = True  

        payload = {
            "Document No": doc.name,
            "series": doc.naming_series,
            "VendorCode": doc.customer,
            "VendorName": doc.customer_name,
            "currency": doc.currency,
            "Satus": doc.status,
            "PostingDate": str(doc.posting_date),
            # "DocumentDate": str(doc.custom_document_date),
            "branch": doc.branch,
            # "custom_bp_reference_no": doc.custom_bp_reference_no,   
            "conversion_rate": doc.conversion_rate,
            "rounding": doc.rounding_adjustment,
            "items": [],
            "BillToAddress":[],
            "ShipToAddress": [],
            "Terms": doc.tc_name ,
        }

        for item in doc.items:
            hsn_code = frappe.db.get_value("Item",item.item_code, "gst_hsn_code")
            payload["items"].append({
                "ItemCode": item.item_code,
                "ItemName": item.item_name,
                "ItemDiscription": item.description,
                "Quantity": item.qty,
                "UnitPrice": item.rate,
                "TaxCode": item.item_tax_template,
                "TotalLC": item.amount, 
                "WarehouseCode": item.warehouse,
                "UoMCode": item.uom,
                "HSNCode": hsn_code,
                # "BatchNo": item.batch_no,
                # "SerialNo": item.serial_no,
                "total_before_discount": item.base_net_amount,
                "discount_percentage": item.discount_percentage,
                # "freight": item.freight,
                "tax": item.item_tax_rate,
                "total": item.base_amount,
                "Remark": item.description
            })

        if doc.customer_address:
            address = frappe.get_doc("Address", doc.customer_address)
            address.flags.ignore_permissions = True
            payload["BillToAddress"].append({
                "AddressName": address.address_title,
                "Street": address.address_line1,
                "City": address.city,
                "State": address.state,
                "Country": address.country,
                "Pincode": address.pincode,
                "GSTIN": address.gstin
            })

        if doc.shipping_address_name:
            ShipToAddress = frappe.get_doc("Address", doc.shipping_address_name)
            ShipToAddress.flags.ignore_permissions = True
            payload["ShipToAddress"].append({
                "AddressName": ShipToAddress.address_title,
                "Street": ShipToAddress.address_line1,
                "City": ShipToAddress.city,
                "State": ShipToAddress.state,
                "Country": ShipToAddress.country,
                "Pincode": ShipToAddress.pincode,
                "GSTIN": ShipToAddress.gstin
            })
        
        response_data.append(payload)       
       
    frappe.response["DeliveryNote"] = response_data


@frappe.whitelist(allow_guest=True)
def ErpSalesInvoice():
    delivery_notes = frappe.db.get_list(
        "Sales Invoice",
        fields=["name"],
        ignore_permissions=True
    )

    response_data = []

    for dn in delivery_notes:
        doc = frappe.get_doc("Delivery Note", dn.name)
        doc.flags.ignore_permissions = True  

        payload = {
            "Document No": doc.name,
            "series": doc.naming_series,
            "VendorCode": doc.customer,
            "VendorName": doc.customer_name,
            "currency": doc.currency,
            "Satus": doc.status,
            "PostingDate": str(doc.posting_date),
            # "DocumentDate": str(doc.custom_document_date),
            "branch": doc.branch,
            # "custom_bp_reference_no": doc.custom_bp_reference_no,  
            "due_date": str(doc.due_date),  
            "conversion_rate": doc.conversion_rate,
            "rounding": doc.rounding_adjustment,
            "items": [],
            "BillToAddress":[],
            "ShipToAddress": [],
            "PaymentTerms": [],
        }

        for item in doc.items:
            hsn_code = frappe.db.get_value("Item",item.item_code, "gst_hsn_code")
            payload["items"].append({
                "ItemCode": item.item_code,
                "ItemName": item.item_name,
                "ItemDiscription": item.description,
                "Quantity": item.qty,
                "UnitPrice": item.rate,
                "TaxCode": item.item_tax_template,
                "TotalLC": item.amount, 
                "WarehouseCode": item.warehouse,
                "UoMCode": item.uom,
                "HSNCode": hsn_code,
                # "BatchNo": item.batch_no,
                # "SerialNo": item.serial_no,
                "total_before_discount": item.base_net_amount,
                "discount_percentage": item.discount_percentage,
                # "freight": item.freight,
                "tax": item.item_tax_rate,
                "total": item.base_amount,
                "Remark": item.description
            })

        address = frappe.get_doc("Address", doc.customer_address)
        address.flags.ignore_permissions = True
        payload["BillToAddress"].append({
            "AddressName": address.address_title,
            "Street": address.address_line1,
            "City": address.city,
            "State": address.state,
            "Country": address.country,
            "Pincode": address.pincode,
            "GSTIN": address.gstin
        })

        ShipToAddress = frappe.get_doc("Address", doc.shipping_address_name)
        ShipToAddress.flags.ignore_permissions = True
        payload["ShipToAddress"].append({
            "AddressName": ShipToAddress.address_title,
            "Street": ShipToAddress.address_line1,
            "City": ShipToAddress.city,
            "State": ShipToAddress.state,
            "Country": ShipToAddress.country,
            "Pincode": ShipToAddress.pincode,
            "GSTIN": ShipToAddress.gstin
        })

        for payment_term in doc.payment_schedule:
            payload["PaymentTerms"].append({
                "DueDate": str(payment_term.due_date),
                "PaymentTerm": payment_term.payment_term,
                "Amount": payment_term.payment_amount,
                "Description": payment_term.description,
                "invoice_portion": payment_term.invoice_portion
            })     

        response_data.append(payload)    
       
    frappe.response["SalesInvoice"] = response_data