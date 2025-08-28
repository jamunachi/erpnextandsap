import frappe

def execute():
    addresses = frappe.get_all("Address", pluck="name")
    for addr in addresses:
        frappe.delete_doc("Address", addr, force=1, ignore_permissions=True)

    customers = frappe.get_all("Customer", pluck="name")
    for cust in customers:
        frappe.delete_doc("Customer", cust, force=1, ignore_permissions=True)


    frappe.db.commit()
