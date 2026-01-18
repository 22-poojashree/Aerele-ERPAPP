// Copyright (c) 2026, Pooja and contributors
// For license information, please see license.txt

frappe.ui.form.on("Material Request", {
	refresh(frm) {
        if(!frm.is_new() && frm.doc.docstatus==1){
            frm.add_custom_button("Purchase Order",function(){
                frappe.model.open_mapped_doc({
                    method:"erpapp.erp_duplicate_app.doctype.material_request.material_request.make_purchase_order",
                    frm:cur_frm,
                });
            },__("Create"));   

            frappe.db.get_value(
                "Purchase Order",
                {
                    material_request:frm.doc.name,
                    docstatus:1,
                },
                "name"
            ).then(r=>{
                if(r && r.message.name){
                    frm.remove_custom_button("Create");
                }
            });
        }
    }
});