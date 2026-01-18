// Copyright (c) 2025, Pooja and contributors
// For license information, please see license.txt

// frappe.ui.form.on("Purchase Order", {
// 	refresh(frm) {
// 		if (!frm.is_new()) {
// 			frm.add_custom_button("Create Payment Entry", function () {
// 				const party_type="Suppliers";
// 				const party=frm.doc.supplier;
// 				const defaults={
// 					payment_type:"Pay",
// 					party_type:party_type,
// 					party:party,
// 					company:frm.doc.company,
// 					paid_amount:frm.doc.total_amt,
// 					received_amount:0,
// 					reference_doctype:frm.doc.doctype,
// 					reference_name:frm.doc.name
// 				};
// 				frappe.new_doc("Payment Entry",defaults);
// 			},__("Create"));
// 		}
// 	}
// }); 

frappe.ui.form.on("Purchase Order",{
	refresh(frm){
		if(!frm.is_new() && frm.doc.docstatus==1 && frm.doc.workflow_state === "Supplier Approved"){
			frm.add_custom_button("Purchase Receipt",function(){
				frappe.model.open_mapped_doc({
					method:"erpapp.erp_duplicate_app.doctype.purchase_order.purchase_order.make_purchase_receipt",
					frm:cur_frm,
				});
			},__("Create"));

			frm.add_custom_button("Create Payment Entry", function () {
				const party_type="Suppliers";
				const party=frm.doc.supplier;
				const defaults={
					payment_type:"Pay",
					party_type:party_type,
					party:party,
					company:frm.doc.company,
					paid_amount:frm.doc.total_amt,
					total_amount:frm.doc.total_amt,
					received_amount:0,
					outstanding_amount:frm.doc.total_amt,
					reference_doctype:frm.doc.doctype,
					reference_name:frm.doc.name
				};
				frappe.new_doc("Payment Entry",defaults);
			},__("Create"));

		}

		if(frm.doc.docstatus==1){
			frappe.db.get_value(
				"Purchase Receipt",
				{
					ref_purchase_order:frm.doc.name,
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

frappe.ui.form.on("Purchase Order", {
	required_by:function(frm){
		frm.doc.table_items.forEach(function(row){
			frappe.model.set_value(row.doctype,row.name,'delivery_date',frm.doc.required_by);
		});
		frm.refresh_field('child_table');
	},
});

// frappe.ui.form.on("Purchase Order",{
// 	refresh(frm){
// 		frm.set_query("warehouse","items_available",function(doc){
// 			return{
// 				filters:{
// 					company:doc.company
// 				}
// 			}
// 		});
// 	}
// });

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
	// quantity: calculate_total_qty,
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


// function make_purchase_invoice(frm){
// 	frappe.model.open_mapped_doc({
// 		method: "erpapp.erp_duplicate_app.doctype.purchase_order.purchase_order.make_purchase_invoice",
// 		frm:cur_frm,
// 	});
// }