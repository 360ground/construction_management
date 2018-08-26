// Copyright (c) 2018, Zoorya Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on('Equipment Contract Table', {
	refresh: function(frm) {

	}
});



frappe.ui.form.on("Equipment Contract Table", "contract_status",
    function(frm) {
var x=0;
var ActiveDocs="";
        frappe.call({
            "method": "frappe.client.get_list",
            args: {
                doctype: "Equipment Contract Table",
                fields :["contract_status","name"],
                name: frm.doc.library_member,
                filters :{
                  equipment_profile : cur_frm.doc.equipment_profile,
                   contract_status : "Active",
                 }
            },
            callback: function (data) {

              //  console.log("gna loop"+x)
               for (var i=0;i<data.message.length;i++)
               {
                ActiveDocs=ActiveDocs+data.message[i].name+"   "

               }


                if(ActiveDocs!=""){
                msgprint(" ","<i>Please Deactivate Active Contracts<i> -\n"+ActiveDocs+"<i>- for Equipment<i> "+cur_frm.doc.equipment_profile)
                //show_alert(ActiveDocs', 5);
                 frappe.model.set_value(frm.doctype,
                    frm.docname, "contract_status","Inactive" );

                }





            }
        })


    });
