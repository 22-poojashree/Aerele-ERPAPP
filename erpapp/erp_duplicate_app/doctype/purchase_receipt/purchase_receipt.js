// Copyright (c) 2026, Pooja and contributors
// For license information, please see license.txt

frappe.ui.form.on("Purchase Receipt",{
    refresh(frm){
        if(!frm.is_new() && frm.doc.docstatus==1){
            frm.add_custom_button("Purchase Invoice",function(){
                frappe.model.open_mapped_doc({
                    method:"erpapp.erp_duplicate_app.doctype.purchase_receipt.purchase_receipt.make_purchase_invoice",
                    frm:cur_frm,
                });
            },__("Create"));
        }
        if(frm.doc.docstatus==1){
            frappe.db.get_value(
                "Purchase Invoice",
                {
                    ref_purchase_receipt:frm.doc.name,
                    docstatus:1,
                },
                "name"
            ).then(r=>{
                if(r && r.message.name){
                    frm.remove_custom_button("Create");
                }
            });
        }

        if(frm.doc.pr_status==="Paid"){
            frm.remove_custom_button("Create");
        }
    },
});

frappe.ui.form.on("Purchase Receipt",{
    required_by:function(frm){
        frm.doc.table_items.forEach(function(row){
            frappe.model.set_value(row.doctype,row.name,"delivery_date",frm.doc.required_by);
        });
        frm.refresh_field('child_table');
    },
});

frappe.ui.form.on("Items Available",{
	quantity:function(frm,cdt,cdn){
		var row=locals[cdt][cdn];
		frappe.model.set_value(cdt,cdn,"total_amount",(row.quantity*row.rate)|| 0);
	},
	rate:function(frm,cdt,cdn){
		var row=locals[cdt][cdn];
		frappe.model.set_value(cdt,cdn,"total_amount",(row.quantity*row.rate) || 0);
	},
	item:function(frm,cdt,cdn){
		let row=locals[cdt][cdn];
		if(!row.item) return;

		frappe.db.get_value("Items",row.item,'rate')
			.then(r =>{
				let fetched_rate=r.message.rate;
				if(fetched_rate && !row.rate){
					frappe.model.set_value(cdt,cdn,'rate',fetched_rate);
				}
			});
	},
	total_amount: calculate_totals
});

function calculate_totals(frm){
	let amt=0;
	let qty=0;
	frm.doc.table_items.forEach(function(row){
		amt+=flt(row.total_amount);
		qty+=flt(row.quantity);
	});
	frm.set_value('total_qty',qty);
	frm.set_value('total_amt',amt);
}
