# Copyright (c) 2026, Pooja and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.model.mapper import get_mapped_doc

@frappe.whitelist()
def make_purchase_order(source_name):
    mr=frappe.get_doc("Material Request",source_name)
    if mr.docstatus!=1:
        frappe.throw("Material Request should be submitted to create Material Request")
        
    def postprocess(source_doc,target_doc):
        target_doc.material_request=source_doc.name
        target_doc.run_method("set_missing_values")
    
    doc=get_mapped_doc(
		"Material Request",
		source_name,
		{
			"Material Request":{
				"doctype":"Purchase Order",
				"field_map":{
					"name":"material_request",
				},
			},
			"Material Request Item":{
				"doctype":"Items Available",
				"field_map":{
					"item":"item",
					"quantity":"quantity",
					"rate":"rate",
					"tar_warehouse":"warehouse",
					"uom":"uom",
					"name":"material_request_item"
				},
			},
		},
		postprocess=postprocess
	)
    return doc

class MaterialRequest(Document):
	pass
