import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields

def execute():
    create_custom_fields(CREATE_FIELDS, ignore_validate=True)

CREATE_FIELDS={
      "Customer":[
         {
         "label":"Card Code",  
         "fieldname": "custom_card_code",
         "fieldtype": "Data",
         "insert_after": "customer_name",
         "read_only": 1,
         "hidden": 1,
         "is_system_generated": 0
        },
      ]
}
      