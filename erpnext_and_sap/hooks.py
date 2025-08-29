app_name = "erpnext_and_sap"
app_title = "ERPNEXT and SAP"
app_publisher = "DTech ERP"
app_description = "ERPNEXT and SAP"
app_email = "dtecherpnext@gmail.com"
app_license = "mit"

# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "erpnext_and_sap",
# 		"logo": "/assets/erpnext_and_sap/logo.png",
# 		"title": "ERPNEXT and SAP",
# 		"route": "/erpnext_and_sap",
# 		"has_permission": "erpnext_and_sap.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/erpnext_and_sap/css/erpnext_and_sap.css"
# app_include_js = "/assets/erpnext_and_sap/js/erpnext_and_sap.js"

# include js, css files in header of web template
# web_include_css = "/assets/erpnext_and_sap/css/erpnext_and_sap.css"
# web_include_js = "/assets/erpnext_and_sap/js/erpnext_and_sap.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "erpnext_and_sap/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "erpnext_and_sap/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "erpnext_and_sap.utils.jinja_methods",
# 	"filters": "erpnext_and_sap.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "erpnext_and_sap.install.before_install"
# after_install = "erpnext_and_sap.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "erpnext_and_sap.uninstall.before_uninstall"
# after_uninstall = "erpnext_and_sap.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "erpnext_and_sap.utils.before_app_install"
# after_app_install = "erpnext_and_sap.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "erpnext_and_sap.utils.before_app_uninstall"
# after_app_uninstall = "erpnext_and_sap.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "erpnext_and_sap.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# DocType Class
# ---------------
# Override standard doctype classes

# override_doctype_class = {
# 	"ToDo": "custom_app.overrides.CustomToDo"
# }

# Document Events
# ---------------
# Hook on document methods and events

doc_events = {
	"Material Request": {
        "after_insert": "erpnext_and_sap.event.material_request.push_material_request_to_sap"
    },
    # "Sales Order": {
    #     "after_insert": "erpnext_and_sap.event.sales_order.push_sales_order_to_sap"
    # }
}
# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"erpnext_and_sap.tasks.all"
# 	],
# 	"daily": [
# 		"erpnext_and_sap.tasks.daily"
# 	],
# 	"hourly": [
# 		"erpnext_and_sap.tasks.hourly"
# 	],
# 	"weekly": [
# 		"erpnext_and_sap.tasks.weekly"
# 	],
# 	"monthly": [
# 		"erpnext_and_sap.tasks.monthly"
# 	],
# }

scheduler_events = {
    "cron": {
        "* * * * *": [
            "erpnext_and_sap.api.sync_warehouses_from_sap",
            "erpnext_and_sap.api.sync_item_from_sap",
            "erpnext_and_sap.api.sync_item_price_list_from_sap",
            "erpnext_and_sap.api.sync_customers_from_sap",
        ]
    }
}


# Testing
# -------

# before_tests = "erpnext_and_sap.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "erpnext_and_sap.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "erpnext_and_sap.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["erpnext_and_sap.utils.before_request"]
# after_request = ["erpnext_and_sap.utils.after_request"]

# Job Events
# ----------
# before_job = ["erpnext_and_sap.utils.before_job"]
# after_job = ["erpnext_and_sap.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"erpnext_and_sap.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

