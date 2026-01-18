# Copyright (c) 2025, Pooja and contributors
# For license information, please see license.txt

import frappe
from frappe.utils import flt,today,getdate,add_days,nowdate
from frappe.model.document import Document
from frappe.model.mapper import get_mapped_doc

def item_already_binned(item_name,warehouse,company):
	bin_exists=frappe.db.exists("Bin",{"item":item_name,"warehouse":warehouse,"company":company})
	if bin_exists:
		return True
	else:
		return False

# def sales_item_count(doc,method):
# 	for itm in doc.table_items:
# 		item_name=frappe.db.get_value("Items",itm.item,"item_name")

# 		if item_already_binned(item_name,doc.warehouse,doc.company):
# 			docs=frappe.db.get_all("Bin", filters=[["item","=",item_name],["warehouse","=",doc.warehouse],["company","=",doc.company]],fields=["name","qty"])
# 			for d in docs:
# 				bin_doc=frappe.get_doc("Bin",d.name)
# 				bin_doc.qty-=itm.quantity
# 				bin_doc.save()
# 			frappe.msgprint(f"Item-{item_name} saled of quantiy {itm.quantity}")
# 			frappe.db.commit()

# def cancel_sale(doc,method):
# 	for itm in doc.table_items:
# 		item_name=frappe.db.get_value("Items",itm.item,"item_name")

# 		if item_already_binned(item_name,doc.warehouse,doc.company):
# 			docs=frappe.db.get_all("Bin",filters=[["item","=",item_name],["warehouse","=",doc.warehouse],["company","=",doc.company]],fields=["name","qty"])
# 			for d in docs:
# 				bin_doc=frappe.get_doc("Bin",d.name)
# 				bin_doc.qty+=flt(itm.quantity)
# 				bin_doc.save()
# 			frappe.msgprint(f"Item -{item_name} , the sale was cancenlled...")
# 			frappe.db.commit()

def calculate_totalAmount(doc,method):
	for itm in doc.table_items:
		if itm.quantity and itm.rate:
			itm.total_amount=flt(itm.quantity)*flt(itm.rate)


@frappe.whitelist()
def make_sales_invoice(source_name):
	so=frappe.get_doc("Sales Order",source_name)
	if so.docstatus!=1:
		frappe.throw("Sales Order must be submitted to create Sales Invoice")
	
	def postprocess(source_doc,target_doc):
		target_doc.run_method("set_missing_values")
		target_doc.run_method("calculate_taxes_and_totals")
  		
		target_doc.ref_doctype="Sales Order"
		target_doc.ref_sales_order=so.name
		
	mapping={
		"Sales Order":
		{
			"doctype":"Sales Invoice",
   			"field_map":
			{
				"name":"sales_order"
			}
		},
		"Items Available":
		{
			"doctype":"Items Available",
			"field_map":
			{
				"item":"item",
				"delivery_date":"delivery_date",
				"quantity":"quantity",
				"uom":"uom",
				"rate":"rate",
				"total_amount":"total_amount",
				"warehouse":"warehouse"
			}
		},
	}
	invoice=get_mapped_doc(
		"Sales Order",
		source_name,
		mapping,
		target_doc=None,
		postprocess=postprocess
	)
	return invoice
	
 
class SalesOrder(Document):
	def validate(self):
		self.valdidate_company_warehouse()
		# self.validate_items_quantity()
		self.check_unique_items_added()
		self.validate_date()
		self.validate_negative_values()
	
	def valdidate_company_warehouse(self):
		for itm in self.table_items:
			whouse_company=frappe.db.get_value("Warehouses",itm.warehouse,"company")
			if(self.company!=whouse_company):
				frappe.throw("Selected warehouse should be in the selected company...")

	# def validate_items_quantity(self):
	# 	for itm in self.table_items:
	# 		item_name=frappe.db.get_value("Items",itm.item,"item_name")
	# 		if item_already_binned(item_name,itm.warehouse,self.company):
	# 			available_qty=frappe.db.get_value("Bin",{"item":item_name,"warehouse":itm.warehouse,"company":self.company},"qty")
	# 			if itm.quantity>available_qty:
	# 				frappe.throw(f"Item {itm.item} has only {available_qty} quantity available")
	# 		else:
	# 			frappe.throw(f"Item {item_name} is not present in bin.")
	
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
	def calculate_totals(self,doc):
		total_qty=0
		total_amt=0
		for itm in doc.table_items:
			total_qty+=flt(itm.quantity)
			total_amt+=flt(itm.rate)*flt(itm.quantity)
		doc.total_qty=total_qty
		doc.total_amt=total_amt
  
	def on_submit(self):
		self.make_purchase_order_on_shortage()
  
	def make_purchase_order_on_shortage(self):
		supplier_items={}

		for itm in self.table_items:
			avail_qty=frappe.db.get_value("Bin",{"item": itm.item,"warehouse":itm.warehouse},"qty") or 0
			print(f"Available qty:{avail_qty}")
			required_qty=flt(itm.quantity)
			print(f"Required qty:{required_qty}")
			if avail_qty>=required_qty:
				continue

			shortage_qty=required_qty-avail_qty
			supplier=frappe.db.get_value("Items",itm.item,"default_supplier")

			if not supplier:
				frappe.throw(f"Default Supplier not set for item {itm.item}")
    
			if supplier not in supplier_items:
				supplier_items[supplier]=[]

			supplier_items[supplier].append({
				"item":itm.item,
				"quantity":shortage_qty,
				"uom":itm.uom,
				"warehouse":itm.warehouse,
				"rate":itm.rate,
				"schedule_date":add_days(nowdate(),1),
			})
   
		for supplier,items in supplier_items.items():
			self.create_purchase_order(supplier,items)
   
	def create_purchase_order(self,supplier,items):
		po=frappe.get_doc({
			"doctype":"Purchase Order",
			"supplier":supplier,
			"company":self.company,
			"table_items":[]
		})
		for itm in items:
			po.append("table_items",{
				"item":itm["item"],
				"quantity":itm["quantity"],
				"uom":itm["uom"],
				"warehouse":itm["warehouse"],
				"rate":itm["rate"],
				"delivery_date":itm["schedule_date"],
			})
		self.calculate_totals(po)
		po.insert(ignore_permissions=True)
		po.submit()
		self.send_email(po.name)
		frappe.msgprint(f"Purchase Order {po.name} created for supplier {supplier} due to item shortage.")

	def send_email(self,po_name):
		po=frappe.get_doc("Purchase Order",po_name)
		company_mail=frappe.db.get_value("Company",po.company,"email")

		recipients=[]
		if company_mail:
			recipients.append(company_mail)
		subject=f"Purchase order {po.name} created; Payment Request"
		message=f"""
		<p>Hello,</p>
		<p>Purchase Order {po.name} has been created and to make further action approve and make payment</p>
		<p>Thank you</p>
		"""
  
		frappe.sendmail(
			recipients=recipients,
			subject=subject,
			message=message
		)