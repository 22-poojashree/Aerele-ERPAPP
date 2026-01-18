// Copyright (c) 2025, Pooja and contributors
// For license information, please see license.txt

frappe.ui.form.on("Purchase Invoice", {
	refresh(frm) {
		if (!frm.is_new() && frm.doc.docstatus==1 && frm.doc.pi_status !=="Paid") {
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
		if(frm.doc.pi_status==="Paid"){
			frm.remove_custom_button("Create");
		}
	},
});

