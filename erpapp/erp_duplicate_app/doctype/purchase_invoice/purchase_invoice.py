# Copyright (c) 2025, Pooja and contributors
# For license information, please see license.txt

import frappe
from frappe.utils import flt,today,getdate
from frappe.model.document import Document

def item_already_binned(item,warehouse,company):
	bin_exists=frappe.db.exists("Bin",{"item":item,"warehouse":warehouse,"company":company})
	if bin_exists:
		return True
	else:
		return False

def delete_item_bin(doc,method):
	for itm in doc.table_items:
		item_name=frappe.db.get_value("Items",itm.item,"item_name")
		docs=frappe.get_all("Bin",filters=[["item","=",item_name],["warehouse","=",itm.warehouse],["company","=",doc.company]],fields=["name","qty"])
		for d in docs:
			bin_doc=frappe.get_doc("Bin",d.name)
			bin_doc.qty-=itm.quantity
			bin_doc.save()
		frappe.db.commit()

# def invoice_set_doc_status(doc,method):
#     if doc.docstatus==1:
#         po=frappe.get_doc("Purchase Order",doc.ref_purchase_order)
#         frappe.db.set_value("Purchase Order",po.name,"status","To receive")
        
# def print_status(doc,method):
#     print("PURCHASE--ORDER",doc.ref_purchase_order)
#     print("PURCHASE--INVOICE",doc.name)

class PurchaseInvoice(Document):
    def validate(self):
        self.check_unique_items_added()
        self.validate_company_warehouse()
        self.validate_date()
        self.validate_negative_values()
        
    def check_unique_items_added(self):
        items_added=[]
        for itm in self.table_items:
            if itm.item in items_added:
                frappe.throw(f"Item {itm.item} added multiple times.")
            items_added.append(itm.item)
            
    def validate_company_warehouse(self):
        for itm in self.table_items:
            wh_company=frappe.db.get_value("Warehouses",itm.warehouse,"company")
            if wh_company!=self.company:
                frappe.throw(f"warehouse {itm.warehouse} does not belong to company {self.company}")
                
    def validate_date(self):
        if getdate(self.required_by) and getdate(self.required_by)<getdate(today()):
            frappe.throw("The date should be in future")
        for itm in self.table_items:
            if getdate(itm.delivery_date)<getdate(today()):
                frappe.throw("The date should be in future")
                break
            
    def validate_negative_values(self):
        for itm in self.table_items:
            if itm.quantity<=0:
                frappe.throw(f"Negative quantity is not allowed")
            if itm.rate<=0:
                frappe.throw(f"Negative rate is not allowed")
            
    def on_submit(self):
        self.create_item_bin()
        self.set_item_rate()
        
    def create_item_bin(self):
        for itm in self.table_items:
            item_name=frappe.db.get_value("Items",itm.item)
            if item_already_binned(item_name,itm.warehouse,self.company):
                docs=frappe.get_all("Bin",filters=[["item","=",item_name],["warehouse","=",itm.warehouse],["company","=",self.company]],fields=["name","qty"])
                for d in docs:
                    bin_doc=frappe.get_doc("Bin",d.name)
                    bin_doc.qty+=itm.quantity
                    bin_doc.save()
                    
            else:
                new_bin=frappe.get_doc({
					"doctype":"Bin",
					"item":item_name,
					"warehouse":itm.warehouse,
					"company":self.company,
					"qty":itm.quantity
				})
                new_bin.insert()
                
    def set_item_rate(self):
        for itm in self.table_items:
            doc=frappe.get_doc("Items",itm.item)
            doc.rate=itm.rate
            doc.save()