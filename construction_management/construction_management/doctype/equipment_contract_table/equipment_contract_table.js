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
        if((cur_frm.doc.contract_status)=="Active"){frappe.call({
            "method": "frappe.client.get_list",
            args: {
                doctype: "Equipment Contract Table",
                fields :["contract_status","name"],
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
                msgprint("Please Deactivate Active Contracts -\n"+ActiveDocs+" - for Equipment "+cur_frm.doc.equipment_profile,"Active Contracts Found")
                //show_alert(ActiveDocs', 5);
                 frappe.model.set_value(frm.doctype,
                    frm.docname, "contract_status","Inactive" );

                } }})}


    });



     frappe.ui.form.on('Equipment Contract Table', {
	equipment_profile:function(frm){

		frappe.call({
			method: "frappe.client.get_value",
			args:{
				doctype: "Equipment Profile",
				filters: {
					name: frm.doc.equipment_profile
				},
				fieldname: ["plate"]
			},
			callback: function(r){
				//console.log(r);
				frm.set_value("plate", r.message.plate);

			}
		})


	}
})
