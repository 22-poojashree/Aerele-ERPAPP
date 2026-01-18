# Copyright (c) 2025, Pooja and contributors
# For license information, please see license.txt

import frappe
from frappe.utils import flt,today,getdate
from frappe.model.document import Document

def item_already_binned(item_name,warehouse,company):
	bin_exists=frappe.db.exists("Bin",{"item":item_name,"warehouse":warehouse,"company":company})
	if bin_exists:
		return True
	else:
		return False


def cancel_sale(doc,method):
	for itm in doc.table_items:
		item_name=frappe.db.get_value("Items",itm.item,"item_name")

		if item_already_binned(item_name,itm.warehouse,doc.company):
			docs=frappe.db.get_all("Bin",filters=[["item","=",item_name],["warehouse","=",itm.warehouse],["company","=",doc.company]],fields=["name","qty"])
			for d in docs:
				bin_doc=frappe.get_doc("Bin",d.name)
				bin_doc.qty+=flt(itm.quantity)
				bin_doc.save()
			frappe.msgprint(f"Item -{item_name} , the sale was cancenlled...")

def calculate_totalAmount(doc,method):
	for itm in doc.table_items:
		if itm.quantity and itm.rate:
			itm.total_amount=flt(itm.quantity)*flt(itm.rate)


class SalesInvoice(Document):
	def validate(self):
		self.valdidate_company_warehouse()
		self.validate_items_quantity()
		self.check_unique_items_added()
		self.validate_date()
		self.validate_negative_values()
    
	def valdidate_company_warehouse(self):
		for itm in self.table_items:
			whouse_company=frappe.db.get_value("Warehouses",itm.warehouse,"company")
			if(self.company!=whouse_company):
				frappe.throw("Selected warehouse should be in the selected company...")

	def validate_items_quantity(self):
		for itm in self.table_items:
			item_name=frappe.db.get_value("Items",itm.item,"item_name")
			if item_already_binned(item_name,itm.warehouse,self.company):
				available_qty=frappe.db.get_value("Bin",{"item":item_name,"warehouse":itm.warehouse,"company":self.company},"qty")
				if itm.quantity>available_qty:
					frappe.throw(f"Item {itm.item} has only {available_qty} quantity available")
			else:
				frappe.throw(f"Item {item_name} is not present in bin.")
    
	def check_unique_items_added(self):
		items_add=[]
		for itm in self.table_items:
			if itm.item in items_add:
				frappe.throw("You have added the same item more than once.")
			items_add.append(itm.item)  
   
	def validate_date(self):
		if getdate(self.delivery_date) and getdate(self.delivery_date)<getdate(today()):
			frappe.throw("The date should be in future")
		for itm in self.table_items:
			if getdate(itm.delivery_date)<getdate(today()):
				frappe.throw("The date should be in future")
	
	def validate_negative_values(self):
		for itm in self.table_items:
			if itm.quantity<0 or itm.rate<0:
				frappe.throw("Negative values are not allowed in quantity or rate")

	def on_submit(self):
		self.sales_item_count()

	def sales_item_count(self):
		for itm in self.table_items:
			item_name=frappe.db.get_value("Items",itm.item,"item_name")

			if item_already_binned(item_name,itm.warehouse,self.company):
				docs=frappe.db.get_all("Bin", filters=[["item","=",item_name],["warehouse","=",itm.warehouse],["company","=",self.company]],fields=["name","qty"])
				for d in docs:
					bin_self=frappe.get_doc("Bin",d.name)
					bin_self.qty-=itm.quantity
					bin_self.save()
				frappe.msgprint(f"Item-{item_name} saled of quantiy {itm.quantity}")
    
