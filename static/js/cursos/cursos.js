$(document).ready(function () {
alert("etrsdskfjjkdlsjfksjfkls")
  $("#loading").hide();


  $("#idconvenio").on("change", function () {

    $("#loading").show();
    var formData = new FormData(document.getElementById("form_estudiantes"));
    var estable = formData.get('idconvenio');
     $.ajax({
        type: "POST",
        dataType: "json",
        url:  "/verificar_rut/verificar_rut_ibm_tandem",
        data: JSON.stringify({
          establecimiento:estable
        }),
        contentType: "application/json; charset=UTF-8",
        cache: false,
        processData: false,
        beforeSend: function () {
          $("#loading").show();
        },
        success: function (data) {
          var datos = data.establecimiento;
          alert(datos);
            /* if (datos.length < 1 || datos[0] == '') {
            cargarDatosModal("danger", "El RUT no tiene ningun datos en IBM ni TANDEM!!", "lg");
            $("#loading").hide();
            limpiarCampos();
          }
          else {
            var datosmodal = [];
            let i = 0;
            let tam = datos.length;
            var cadena = `${'Datos del RUT : '} ${rut_empresa} ${'-'} ${dv_empresa} ${'en IBM y TANDEM :'}`;
            datosmodal.push(["CLI_CIC", "Tipo Cliente", " Oficina ", " Tipo Banca ", " Empresa/Persona ", " Sistema"]);
            while (i < tam) {
              //alert(datos[i]);
              datosmodal.push(datos[i]);
              i++;
            } */
/* 
            cargarDatosModal("info", cadena, "lg", datosmodal);
            $("#loading").hide();
            limpiarCampos(); */

          
        },
        error: function (jqXhr, textStatus, errorThrown) {
          if (jqXhr.status == 401) {
            error_unauthorized();
          } else {
            $.notify({
            icon: 'fa fa-times-circle',
            message: "No se proceso."
          }, {
            type: 'danger'
          });
          }
          $("#loading").hide();
          limpiarCampos();
        }

      }, 800000); // Tiempo de espera para procesar el Ajax
    

  });

  function limpiarCampos() {
  $('#idconvenio').val("");
  $('#cboTipoRutUsuario').val("");
}


  // Valida el rut empresa
/*   $("#inputRutEmpresa").on("change", function () {
    var txtRutempresa = document.getElementById('inputRutEmpresa');
    var esValido = checkRut(txtRutempresa);
    if (esValido == false) {
      if (txtRutempresa.value != "") {
        $('#inputRutEmpresa').val("");
        $('#inputRutEmpresa').focus();
        cargarDatosModal("danger", "Debe ingresar un rut de apoderado valido valido.!!!");
      }
    }
  });

  $("#inputRutEmpresa").on("focusout", function () {
    var txtRutempresa = document.getElementById('inputRutEmpresa');
    var esValido = checkRut(txtRutempresa);
    if (esValido == false) {
      $('#inputRutEmpresa').val("");
      $('#inputRutEmpresa').focus();
    }
  }); */


});
