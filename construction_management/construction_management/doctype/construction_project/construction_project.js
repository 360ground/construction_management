// Copyright (c) 2017, Zoorya Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on('Construction Project', {
	refresh: function(frm) {
    console.log("========  GNA CALL ==========");
    calculatevariance(frm,onfinish1());
	}
});

/*frappe.ui.form.on('Construction Project', {
	contract_amount: function(frm) {
    var cont_amnt=frm.doctype.contract_amount;
	}
});*/



frappe.ui.form.on("Construction Project", {
  expected_start_date: function(frm) {
  var expected_start_date = frm.doc.expected_start_date;
  var expected_end_date = frm.doc.expected_end_date;b
    if((typeof expected_start_date !== 'undefined') && (typeof expected_end_date !== 'undefined')) {
      var start = new Date(expected_start_date.replace( /(\d{2})-(\d{2})-(\d{4})/, "$2/$1/$3"));
		  var end =  new Date(expected_end_date.replace( /(\d{2})-(\d{2})-(\d{4})/, "$2/$1/$3"));
		  var time_diff = Math.abs(end.getTime() - start.getTime());
		  var contract_duration = Math.ceil(time_diff / (1000 * 3600 * 24)); 
      frm.set_value('contract_duration',  contract_duration);
      frm.set_value('remaining_date', contract_duration);
        refresh_field('remaining_date');
      refresh_field('contract_duration');
    }
  }


});
var globaldailyentries=0 ;
var globalactiveactivites=0;
var totalentry=0;


function calculatevariance(frm){
console.log("======== Starting log ==========");


    frappe.call({
    method : "frappe.client.get_list",
    args: {
        doctype: "Daily Entry",
      //  project : frm.doc.project
        //fields :[],
       filters :{
    project : cur_frm.doc.name
       },
      fieldname:[]
    },
    callback: function (data)
    {///////////------//////////////////
   // console.log(data.message[0]);
    console.log(cur_frm.doc.name);

    if (typeof data.message !== "undefined"){

    var dailyentries =new Array(data.message.length);
    var activeactivites= new Array(data.message.length);

    console.log(data.message.length);
    console.log(dailyentries.length)
    for (var i=0;i<data.message.length;i++)
    {

    console.log(data.message[i].name);
    var lastname=data.message[i].name;

    /////================================



    frappe.call({
    method : "frappe.client.get",
    args: {
        doctype: "Activity Entry",
      //  project : frm.doc.project
        fields :["amout"],
       filters :{
    parent : data.message[i].name
       },
      fieldname:[]
    },
    callback: function (data2)
    {
    if (typeof data2.message !== "undefined"){
    //console.log(data.message.activities);
   // console.log(data2.message.amout)
    //console.log(data2.message.activity)
    var currentunitprice;
    dailyentries[i]=data2.message.amout;
    activeactivites[i]=data2.message.activity;

    frappe.call({
    method : "frappe.client.get",
    args: {
        doctype: "Activity Planning",
      //  project : frm.doc.project
        fields :["unit_rate"],
       filters :{

    //activity : activeactivites[i]
       },
      fieldname:[]
    },
    callback: function (data3)
    {
    if (typeof data3.message !== "undefined"){
    //console.log(data.message.activities);
   // console.log(data2.message.amout)
    //console.log(data2.message.activity)
    console.log(data3.message.activity+"*****");

    //totalentry=totalentry+Number(data2.message.amout);
    console.log(data3.message.unit_rate);
    currentunitprice=data3.message.unit_rate;
    totalentry=totalentry+(data2.message.amout*currentunitprice);
    //console.log(totalentry);
    //onfinish1(frm);
    frm.set_value('variance', ((data3.message.contract_amount*currentunitprice)-totalentry));
refresh_field('variance');
    //if(lastname.localeCompare(data2.message.parent)==0) onfinish1();

}
}


    });


    //totalentry=totalentry+Number(data2.message.amout);

    //if(lastname.localeCompare(data2.message.parent)==0) onfinish1();

}
}


    });
////=================================
}


    globalactiveactivites=activeactivites;
    globaldailyentries=dailyentries;
//   /* console.log(globaldailyentries.length());
//    console.log.(globalactiveactivites.length());
}
    }


   });

console.log("========  log End ==========");
}
function onfinish1(frm)
{
console.log("after")
console.log(totalentry);
//frm.set_value('variance', totalentry);
//refresh_field('variance');
//console.log(globaldailyentries.length);
//console.log.(globalactiveactivites.length);




}
frappe.ui.form.on("Construction Project", {

  expected_end_date: function(frm) {
  var expected_start_date = frm.doc.expected_start_date;
  var expected_end_date = frm.doc.expected_end_date;
    if((typeof expected_start_date !== 'undefined') && (typeof expected_end_date !== 'undefined')) {
      var start = new Date(expected_start_date.replace( /(\d{2})-(\d{2})-(\d{4})/, "$2/$1/$3"));
		  var end =  new Date(expected_end_date.replace( /(\d{2})-(\d{2})-(\d{4})/, "$2/$1/$3"));
		  var time_diff = Math.abs(end.getTime() - start.getTime());
		  var contract_duration = Math.ceil(time_diff / (1000 * 3600 * 24)); 
      frm.set_value('contract_duration',  contract_duration);
      frm.set_value('remaining_date', contract_duration);
       refresh_field('remaining_date');
      refresh_field('contract_duration');
    }
  }
 // console.log("========  GNA CALL ==========");
  //calculatevariance(frm);
});

frappe.ui.form.on("Human Resource Request", "monthly_salary", function(frm,cdt,cdn) {
    var d = locals[cdt][cdn];
    var monthly_salary = d["monthly_salary"];
    if(typeof monthly_salary !== 'undefined'){
      var daily_payment = monthly_salary / 30;
      frappe.model.set_value(d.doctype, d.name, "daily_payment", daily_payment);
    }
});


frappe.ui.form.on("Human Resource Request", "daily_payment", function(frm,cdt,cdn) {
    var d = locals[cdt][cdn];
    var daily_payment = d["daily_payment"];
    if(typeof daily_payment !== 'undefined'){
      var monthly_salary = daily_payment * 30;
      frappe.model.set_value(d.doctype, d.name, "monthly_salary", monthly_salary);
    }
});
