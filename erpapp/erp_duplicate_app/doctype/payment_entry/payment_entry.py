# Copyright (c) 2025, Pooja and contributors
# For license information, please see license.txt

import frappe
from frappe.utils import flt
from frappe.model.document import Document

# @frappe.whitelist()
# def make_payment_entry(doc_type,po_name):
#     if doc_type=="Purchase Order":
#         po = frappe.get_doc("Purchase Order", po_name)
#         party_name=frappe.db.get_value("Suppliers",po.supplier,"suppiler_name")
#         pe = frappe.get_doc({
# 			"doctype": "Payment Entry",
# 			"payment_type": "Pay",
# 			"party_name": party_name,
# 			"paid_amount": po.total_amt,
# 			"received_amount": 0,
# 			"reference_doctype": "Purchase Order",
# 			"reference_name": po.name,
# 			"company": po.company,
			
# 		})
#         print(pe.as_dict(True))
#         pe.insert(ignore_permissions=True)
		
#     elif doc_type=="Sales Order":
#         so = frappe.get_doc("Sales Order", po_name)
#         party_name=frappe.db.get_value("Customers",so.customer,"customer_name")
#         pe = frappe.get_doc({
# 			"doctype": "Payment Entry",
# 			"payment_type": "Receive",
# 			"party_name": party_name,
# 			"paid_amount": 0,
# 			"received_amount": so.total_amt,
# 			"reference_doctype": "Sales Order",
# 			"reference_name": so.name,
# 			"company": so.company,
# 		})
#         print(pe.as_dict(True))
#         pe.insert(ignore_permissions=True)

#     return {"payment_entry": pe.name}


#-----------------------------------------------#
# def set_doc_status(doc,method):
# 	if doc.docstatus!=1:
# 		return 
# 	pi=frappe.get_doc("Purchase Invoice",doc.reference_name)
# 	total_paid=flt(doc.paid_amount or 0)+flt(doc.received_amount or 0)
# 	total_amount=flt(doc.total_amount or 0)
	
# 	if total_amount>0 and total_paid>=total_amount:
# 		frappe.db.set_value("Purchase Invoice",doc.reference_name,"status","Paid")
# 		ref_po=pi.get("ref_purchase_order")
# 		if ref_po and frappe.db.exists("Purchase Order",ref_po):
# 			frappe.db.set_value("Purchase Order",ref_po,"status","Completed")
# 	elif total_paid<total_amount:
# 		frappe.db.set_value("Purchase Invoice",doc.reference_name,"status","Partially Paid")
# 		ref_po=pi.get("ref_purchase_order")
# 		if ref_po and frappe.db.exists("Purchase Order",ref_po):
# 			frappe.db.set_value("Purchase Order",ref_po,"status","To receive")
   
		# pi=frappe.get_doc("Purchase Invoice",doc.reference_name)
		# if doc.paid_amount+doc.received_amount==doc.total_amount:
		# 	frappe.db.set_value("Purchase Invoice",doc.reference_name,"status","Paid")
		# 	po=frappe.get_doc("Purchase Order",po.name)
		# 	frappe.db.set_value("Purchase Order",po.name,"status","Completed")
		# elif doc.paid_amount+doc.received_amount<doc.total_amount:
		# 	frappe.db.set_value("Purchase Invoice",doc.reference_name,"status","Partially Paid")
		# 	po=frappe.get_doc("Purchase Order",po.name)
		# 	frappe.db.set_value("Purchase Order",po.name,"status","To receive")

@frappe.whitelist()
def get_payment_details(doctype,docname):
    inv=frappe.get_doc(doctype,docname)
    grand_total=flt(inv.total_amt or 0)
    
    received_amt=frappe.db.sql("""
		SELECT IFNULL(SUM(amt_received),0)
		FROM `tabTransactions`
		WHERE ref_invoice=%s
	    AND docstatus=1
	""", (docname))[0][0]
    
    received_amt=flt(received_amt or 0)
    if received_amt>0:
        outstanding_amount=grand_total-received_amt
    else:
        outstanding_amount=grand_total
        
    if outstanding_amount<0:
        outstanding_amount=0
    return{
		"grand_total":grand_total,
		"received_amt":received_amt,
		"outstanding_amount":outstanding_amount
	}
        
    
  
class PaymentEntry(Document):
			
	def on_submit(self):
		self.after_submit_fetch_values()
		# self.set_doc_status()
		# self.maintain_accounts()
		self.send_paid_notification()
  
	def after_submit_fetch_values(self):
		if not self.table_reference:
			return
		for row in self.table_reference:
			paid_amt=flt(row.allocated)
			if row.allocated<=0:
				continue

			exist_doc=frappe.db.exists("Transactions",{
					"ref_doctype": row.ref_doctype,	
					"ref_invoice":row.ref_docname
			})
   
			print(f"exist_doc:{exist_doc}")
			if exist_doc:
				print("if part")
				trans_doc=frappe.get_doc("Transactions",exist_doc)
				curr=flt(trans_doc.get_value("amt_received"))
				new_amt=curr+paid_amt
				frappe.db.set_value("Transactions",trans_doc,"amt_received",new_amt)
    
			else:
				print("else part")
				trans_doc=frappe.get_doc({
					"doctype":"Transactions",
					"ref_doctype":row.ref_doctype,
					"ref_invoice":row.ref_docname,
					"total_amount":row.grand_total,
					"amt_received":paid_amt
				})
				trans_doc.insert(ignore_permissions=True)
				trans_doc.submit()

	# def set_doc_status(self):
	# 	if(self.payment_type=="Receive"):
	# 		si=frappe.get_doc("Sales Invoice",self.reference_name)
	# 		if(self.outstanding_amount==0):
	# 			frappe.db.set_value("Sales Invoice",si.name,"si_status","Paid")
	# 			so=frappe.db.set_value("Sales Order",si.ref_sales_order,"so_status","Completed")
	# 		elif(self.outstanding_amount>0 and self.outstanding_amount<self.total_amount):
	# 			frappe.db.set_value("Sales Invoice",si.name,"si_status","Partially Paid")
	# 			so=frappe.db.set_value("Sales Order",si.ref_sales_order,"so_status","To receive")
	# 		else:
	# 			frappe.db.set_value("Sales Invoice",si.name,"si_status","UnPaid")
	# 			so=frappe.db.set_value("Sales Order",si.ref_sales_order,"so_status","To receive")

	# 	elif(self.payment_type=="Pay"):
	# 		pi=frappe.get_doc("Purchase Invoice",self.reference_name)
	# 		if(self.outstanding_amount==0):
	# 			frappe.db.set_value("Purchase Invoice",pi.name,"pi_status","Paid")
	# 			po=frappe.db.set_value("Purchase Order",pi.ref_purchase_order,"po_status","Completed")
	# 		elif(self.outstanding_amount>0 and self.outstanding_amount<self.total_amount):
	# 			frappe.db.set_value("Purchase Invoice",pi.name,"pi_status","Partially Paid")
	# 			so=frappe.db.set_value("Purchase Order",pi.ref_purchase_order,"po_status","To receive")
	# 		else:
	# 			frappe.db.set_value("Purchase Invoice",pi.name,"pi_status","UnPaid")
	# 			so=frappe.db.set_value("Purchase Order",pi.ref_purchase_order,"po_status","To receive")
	
	# def maintain_accounts(self):
	# 	if(self.payment_type=="Pay"):
	# 		company=frappe.get_doc("Company",self.company)
	# 		company.total_amount-=self.paid_amt
	# 		company.save()
	# 	elif(self.payment_type=="Receive"):
	# 		company=frappe.get_doc("Company",self.company)
	# 		company.total_amount+=self.paid_amount
	# 		company.save()
 
	def send_paid_notification(self):
		supplier_email=frappe.db.get_value("Suppliers",self.party,"supplier_mail")
		if not supplier_email:
			frappe.throw(f"Supplier {self.party} does not have an email address.")
		frappe.sendmail(
			recipients=[supplier_email],
			subject=f"Payment Entry {self.name} Submitted",
			message=f"""
			<p>Dear {self.party},</p>
			<p>The Payment Entry has been submitted.</p>
			"""
		)
		frappe.msgprint(f"Notification sent to {self.party}.")