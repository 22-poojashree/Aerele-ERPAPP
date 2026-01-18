# Copyright (c) 2025, Pooja and contributors
# For license information, please see license.txt

import frappe
from frappe.utils import flt,today,getdate
from frappe.model.document import Document
from frappe.model.mapper import get_mapped_doc

def item_already_binned(item,warehouse,company):
	bin_exists=frappe.db.exists("Bin",{"item":item,"warehouse":warehouse,"company":company})
	if bin_exists:
		return True
	else:
		return False

def calculate_totalAmount(doc,method):
	for item in doc.table_items:
		if item.quantity and item.rate:
			item.total_amount=flt(item.quantity)*flt(item.rate)
   


@frappe.whitelist()
def make_purchase_receipt(source_name):
    po=frappe.get_doc("Purchase Order",source_name)
    if po.docstatus!=1:
        frappe.throw("Purchase order should be submitted to create purchase receipt")
        
    def postprocess(source_doc,target_doc):
        target_doc.run_method("set_missing_values")
        target_doc.run_method("calculate_taxes_and_totals")
        
        target_doc.ref_doctype="Purchase Order"
        target_doc.ref_purchase_order=po.name
        
    mapping={
        "Purchase Order":{
            "doctype":"Purchase Receipt",
            "field_map":{
                "name":"purchase_order",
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
        "Purchase Order",
        source_name,
        mapping,
        target_doc=None,
        postprocess=postprocess
    )
    return doc

class PurchaseOrder(Document):
    def validate(self):
        self.check_supplier()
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

    def check_supplier(self):
        if not self.supplier:
            frappe.throw("You must select the supplier")

    def on_submit(self):
        self.send_notification()
        
    def send_notification(self):
        supplier_email=frappe.db.get_value("Suppliers",self.supplier,"supplier_mail")
        if not supplier_email:
            frappe.throw(f"Supplier {self.supplier} does not have an email address.")
            
        items_list=", ".join([item.item for item in self.table_items])
        
        frappe.sendmail(
            recipients=[supplier_email],
            subject=f"Purchase Order {self.name} Submitted",
            message=f"""
        <p>Dear Supplier,</p>
        <p>The Purchase Order has been submitted.</p>
        <p>
            <b>Purchase Order ID:</b> {self.name}<br>
            <b>Items Count:</b> {len(self.table_items)}<br>
            <b>Items:</b> {items_list}
        </p>
        <p>Regards,<br>{self.company}</p>
        """
    )
        frappe.msgprint(f"Notification sent to {self.supplier}.")
        