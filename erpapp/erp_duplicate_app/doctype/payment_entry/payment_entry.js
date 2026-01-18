// Copyright (c) 2025, Pooja and contributors
// For license information, please see license.txt

frappe.ui.form.on("Payment Entry",{
    refresh(frm){
        frm.set_value("party_type",frm.doc.payment_type==="Pay" ? "Suppliers":"Customers");
        if(!frm.is_new()){
            return;
        }
        reference_doctype_field(frm);
        reference_name_field(frm);
    },
    // paid_amount(frm){
    //     let total=frm.doc.grand_total ||0;
    //     let received=frm.doc.received_amount||0;
    //     let paid=frm.doc.paid_amount||0;
    //     frm.set_value("outstanding_amount",total-(received+paid));
    // },
    allocated:calculate_total_allocated,
    paid_amount:calculate_allocated_unallocated,

    party_type(frm){
        reference_doctype_field(frm);
        frm.clear_table("table_reference");
        frm.refresh_field("table_reference");
        reference_name_field(frm);
    },
})

frappe.ui.form.on("Reference Table",{
    allocated(frm,cdt,cdn){
        calculate_total_allocated(frm);
    },

    ref_docname(frm,cdt,cdn){
        let row=locals[cdt][cdn];
        if(!row.ref_doctype || !row.ref_docname) return;

        if(!["Purchase Order","Sales Invoice","Purchase Invoice"].includes(row.ref_doctype)) return;

        frappe.call({
            method:"erpapp.erp_duplicate_app.doctype.payment_entry.payment_entry.get_payment_details",
            args:{
                doctype:row.ref_doctype,
                docname:row.ref_docname
            },
            callback:function(r){
                if(!r.message) return;

                frappe.model.set_value(cdt,cdn,"grand_total",r.message.grand_total);
                frappe.model.set_value(cdt,cdn,"outstanding",r.message.outstanding_amount);
                frappe.model.set_value(cdt,cdn,"allocated",r.message.outstanding_amount);

            }
        });
    }

});

function calculate_total_allocated(frm){
    let total_allocated=0;
    frm.doc.table_reference.forEach(function(row){
        total_allocated+=row.allocated || 0;
    });
    frm.set_value("total_allocated_amount",total_allocated);
}

function calculate_allocated_unallocated(frm){
    let amount=frm.doc.paid_amount-frm.doc.total_allocated_amount;
    if(amount>0){
        frm.set_value("unallocated_amount",amount);
    }
    else{
        frm.set_value("unallocated_amount",0);
    }
    frm.set_value("difference_amount",amount);
}

function reference_doctype_field(frm){
    if(!frm.fields_dict.table_reference) return;

    frm.fields_dict.table_reference.grid.get_field("ref_doctype").get_query=function(doc,cdt,cdn){
        if(frm.doc.party_type==="Customers"){
            return{
                filters:{name:["in",["Sales Order","Sales Invoice"]]}
            };
        }
        else if(frm.doc.party_type==="Suppliers"){
            return{
                filters:{name:["in",["Purchase Order","Purchase Invoice"]]}
            };
        }
        return{};
    };
}

