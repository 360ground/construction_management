// Copyright (c) 2018, Zoorya Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on('Fuel Log Entry', {
	validate: function(frm) {
			alert("validate method called");
	}
});



/*
frappe.ui.form.on('Fuel Log Entry', {
    plate_add: function(frm) {
      console.log("Add");
   },
   plate_remove: function(frm) {
      console.log("Rem");
   }
});
*/
