// Copyright (c) 2018, Zoorya Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on('Equipment Request', {
	refresh: function (frm) {
		// console.log(frm.docstatus);

	}
});

cur_frm.add_fetch("requested_by", "employee_name", "full_name_1");
cur_frm.add_fetch("checked_by", "employee_name", "full_name_2");
cur_frm.add_fetch("approved_by", "employee_name", "full_name_3");



console.log(cur_frm.doc.docstatus);



frappe.ui.form.on("Equipment Request",{
	refresh: function(frm) {
		if(cur_frm.doc.document_status !== "closed"){
        frm.add_custom_button(__("Close"), function() {
			document_status = "closed";	
			cur_frm.set_df_property("field_name", "read_only", 1);  
			cur_frm.set_value('document_status', document_status);
			console.log(cur_frm.doc.document_status);
			// cur_frm.set_df_property("field_name", "read_only", 1); 
			if(document_status === "closed"){

			}

		
		}, __("Status"));

	}else{
		frm.add_custom_button(__("Re-open"), function() {
			document_status = "open";	
			cur_frm.set_df_property("field_name", "read_only", 1);  
			cur_frm.set_value('document_status', document_status);
			console.log(cur_frm.doc.document_status);
			// cur_frm.set_df_property("field_name", "read_only", 1); 
			if(document_status === "closed"){

			}

		
		}, __("Status"));

	}
		
        }
    });
