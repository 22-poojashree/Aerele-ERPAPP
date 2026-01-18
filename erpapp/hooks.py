app_name = "erpapp"
app_title = "ERP duplicate App"
app_publisher = "Pooja"
app_description = "A duplicate app of ERP"
app_email = "pooja.mithran2004@gmail.com"
app_license = "mit"

# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "erpapp",
# 		"logo": "/assets/erpapp/logo.png",
# 		"title": "ERP duplicate App",
# 		"route": "/erpapp",
# 		"has_permission": "erpapp.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/erpapp/css/erpapp.css"
# app_include_js = "/assets/erpapp/js/erpapp.js"

# include js, css files in header of web template
# web_include_css = "/assets/erpapp/css/erpapp.css"
# web_include_js = "/assets/erpapp/js/erpapp.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "erpapp/public/scss/website"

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
# app_include_icons = "erpapp/public/icons.svg"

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
# 	"methods": "erpapp.utils.jinja_methods",
# 	"filters": "erpapp.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "erpapp.install.before_install"
# after_install = "erpapp.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "erpapp.uninstall.before_uninstall"
# after_uninstall = "erpapp.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "erpapp.utils.before_app_install"
# after_app_install = "erpapp.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "erpapp.utils.before_app_uninstall"
# after_app_uninstall = "erpapp.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "erpapp.notifications.get_notification_config"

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
	# "*": {
	# 	"on_update": "method",
	# 	"on_cancel": "method",
	# 	"on_trash": "method"
	# }
    "Purchase Order": {
        "validate": "erpapp.erp_duplicate_app.doctype.purchase_order.purchase_order.calculate_totalAmount",
		# "on_cancel":"erpapp.erp_duplicate_app.doctype.purchase_order.purchase_order.delete_item_bin"
    },
    "Purchase Invoice":{
        "on_cancel":"erpapp.erp_duplicate_app.doctype.purchase_invoice.purchase_invoice.cancel_purchase",
    },
    "Sales Order": {
        "validate": "erpapp.erp_duplicate_app.doctype.sales_order.sales_order.calculate_totalAmount",
        # "on_submit":"erpapp.erp_duplicate_app.doctype.sales_order.sales_order.sales_item_count",
        # "on_cancel":"erpapp.erp_duplicate_app.doctype.sales_order.sales_order.cancel_sale"
    },
    "Sales Invoice":{
        # "on_submit":"erpapp.erp_duplicate_app.doctype.sales_invoice.sales_invoice.sales_item_count",
        "on_cancel":"erpapp.erp_duplicate_app.doctype.sales_invoice.sales_invoice.cancel_sale",
    },
    "Payment Entry":{
        # "on_submit":"erpapp.erp_duplicate_app.doctype.payment_entry.payment_entry.after_submit_fetch_values",
    }
}


# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"erpapp.tasks.all"
# 	],
# 	"daily": [
# 		"erpapp.tasks.daily"
# 	],
# 	"hourly": [
# 		"erpapp.tasks.hourly"
# 	],
# 	"weekly": [
# 		"erpapp.tasks.weekly"
# 	],
# 	"monthly": [
# 		"erpapp.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "erpapp.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "erpapp.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "erpapp.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["erpapp.utils.before_request"]
# after_request = ["erpapp.utils.after_request"]

# Job Events
# ----------
# before_job = ["erpapp.utils.before_job"]
# after_job = ["erpapp.utils.after_job"]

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
# 	"erpapp.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

