// Copyright (c) 2025, Pooja and contributors
// For license information, please see license.txt

frappe.ui.form.on("Sales Invoice", {
	refresh(frm) {
        if (!frm.is_new()&& frm.doc.docstatus==1 && frm.doc.si_status !=="Paid") {
			frm.add_custom_button("Create Payment Entry", function () {
				const party_type="Customers";
				const party=frm.doc.customer;				
				const defaults={
					payment_type:"Receive",
					party_type:party_type,
					party:party,
					company:frm.doc.company,
					total_amount:frm.doc.total_amt,
					paid_amount:frm.doc.total_amt,
					received_amount:0,
					reference_doctype:frm.doc.doctype,
					reference_name:frm.doc.name,
				};
				frappe.new_doc("Payment Entry",defaults);
			},__("Create"));
		}
		if(frm.doc.si_status==="Paid"){
			frm.remove_custom_button("Create");
		}
	},
});
