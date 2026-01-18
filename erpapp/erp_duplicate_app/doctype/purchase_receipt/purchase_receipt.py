# Copyright (c) 2026, Pooja and contributors
# For license information, please see license.txt

import frappe
from frappe.utils import flt,today,getdate
from frappe.model.document import Document
from frappe.model.mapper import get_mapped_doc

def calculate_totalAmount(doc,method):
	for item in doc.table_items:
		if item.quantity and item.rate:
			item.total_amount=flt(item.quantity)*flt(item.rate)

@frappe.whitelist()
def make_purchase_invoice(source_name):
    pr=frappe.get_doc("Purchase Receipt",source_name)
    if pr.docstatus!=1:
        frappe.throw("Purchase receipt should be submitted to create purchase receipt")
        
    def postprocess(source_doc,target_doc):
        target_doc.run_method("set_missing_values")
        target_doc.ref_doctype="Purchase Receipt"
        target_doc.ref_purchase_receipt=pr.name
    mapping={
			"Purchase Receipt":{
				"doctype":"Purchase Invoice",
				"field_map":{
					"name":"purchase_receipt",
				}
			},
			"Items Available":{
            "doctype":"Items Available",
            "field_map":{
                "item":"item",
                "delivery_date":"delivery_date",
                "uom":"uom",
                "quantity":"quantity",
                "rate":"rate",
                "total_amount":"total_amount",
                "warehouse":"warehouse"
            }
        },
    }
    doc=get_mapped_doc(
        "Purchase Receipt",
        source_name,
        mapping,
        target_doc=None,
        postprocess=postprocess
    )
    return doc

class PurchaseReceipt(Document):
    def validate(self):
        self.check_unique_items_added()
        self.valdidate_company_warehouse()
        self.validate_date()
        self.validate_negative_values()
        
    def check_unique_items_added(self):
        items_add=[]
        for itm in self.table_items:
            if itm.item in items_add:
                frappe.throw("You have added the same item more than once.")
            items_add.append(itm.item)             
            
    def valdidate_company_warehouse(self):
        for itm in self.table_items:
            whouse_company=frappe.db.get_value("Warehouses",itm.warehouse,"company")
            if self.company!=whouse_company:
                frappe.throw("Check warehouse and company.<br>The warehouse should be in selected company")
            
    def validate_date(self):
        if getdate(self.required_by) and getdate(self.required_by)<getdate(today()):
            frappe.throw("The date should be in future")
        for itm in self.table_items:
            if getdate(itm.delivery_date)<getdate(today()):
                frappe.throw("The date should be in future")
                break
            
    def validate_negative_values(self):
        for itm in self.table_items:
            if itm.quantity<=0 or itm.rate<=0:
                frappe.throw("quantity or rate of item should be non-negative integer")