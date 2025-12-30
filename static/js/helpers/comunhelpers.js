// Función que genera un objeto HTML Select
// nombreIdCbo: Corresponde al ID y NAME con el que se creará el comboBox
// data: Arreglo con las combinacion text:value que se incluirán en el comboBox (Select)
// divTarget: Corresponde al id del DIV donde se va a dejar el comboBox
// cssClass: Estilo a usar, por defecto vacia
// optionDefault: Opción por defecto del Select, por defecto '-- Seleccione una opción --'


function getSelect(nombreIdCbo, data, divTarget, cssClass = '', optionDefault = '-- Seleccione una opción --') {
  txtHtml = '<select class="form-control ' + cssClass + '" id="' + nombreIdCbo + '" name="' + nombreIdCbo + '" required>' +
    '<option value="">' + optionDefault + '</option>';
  data.forEach(element => {
    txtHtml = txtHtml + '<option value="' + element['value'] + '">' + element['text'] + '</option>'
  });
  txtHtml = txtHtml + '</select>';
  $("#" + divTarget).append(txtHtml);
}

function getSelect_no_requerido(nombreIdCbo, data, divTarget, cssClass = '', optionDefault = '-- Seleccione una opción --') {
  txtHtml = '<select class="form-control ' + cssClass + '" id="' + nombreIdCbo + '" name="' + nombreIdCbo + '" >' +
    '<option value="">' + optionDefault + '</option>';
  data.forEach(element => {
    txtHtml = txtHtml + '<option value="' + element['value'] + '">' + element['text'] + '</option>'
  });
  txtHtml = txtHtml + '</select>';
  $("#" + divTarget).append(txtHtml);
}

// Función que llena un combo de ambientes dentro de un formulario
// donde:
// nombreDiv: Corresponde al id del DIV donde se va a dejar el comboBox
// nombreIdCbo: Corresponde al ID y NAME con el que se creará el comboBox
//
function getComboAmbiente(nombreDiv, nombreIdCbo) {
  items = [{ "value": "CERT", "text": "Certificaci&oacute;n" },
  { "value": "INTG", "text": "Integraci&oacute;n" }];
  getSelect(nombreIdCbo, items, nombreDiv)
}

// Función que llena un combo de ambientes incluye Stage dentro de un formulario
// donde:
// nombreDiv: Corresponde al id del DIV donde se va a dejar el comboBox
// nombreIdCbo: Corresponde al ID y NAME con el que se creará el comboBox
//
function getComboAmbienteSTG(nombreDiv, nombreIdCbo) {
  items = [{ "value": "CERT", "text": "Certificaci&oacute;n" },
  { "value": "INTG", "text": "Integraci&oacute;n" },
  { "value": "STG", "text": "Stage" }];
  getSelect(nombreIdCbo, items, nombreDiv)
}
// Función que llena un combo de cuentas con los tipos de cuents
// cuenta Corriente y Cuenta Prima
// donde:
// nombreDiv: Corresponde al id del DIV donde se va a dejar el comboBox
// nombreIdCbo: Corresponde al ID y NAME con el que se creará el comboBox
//
function getComboCCTCPR(nombreDiv, nombreIdCbo) {
  items = [{ "value": "CCT", "text": "Cuenta Corriente" },
  { "value": "CPR", "text": "Cuenta Prima" }];
  getSelect(nombreIdCbo, items, nombreDiv)
}

// Función que llena un combo de ambientes dentro de un formulario
// e incluye la opción de ambos ambientes
// donde:
// nombreDiv: Corresponde al id del DIV donde se va a dejar el comboBox
// nombreIdCbo: Corresponde al ID y NAME con el que se creará el comboBox
//
function getComboAmbienteAmbos(nombreDiv, nombreIdCbo) {
  items = [{ "value": "AMBOS", "text": "Ambos Ambientes" },
  { "value": "CERT", "text": "Certificaci&oacute;n" },
  { "value": "INTG", "text": "Integraci&oacute;n" }];
  getSelect(nombreIdCbo, items, nombreDiv)
}

// Función que activa el formato de select con buscador
// Contiene formato bootstrap
// Esta ordenado de forma alfabetica de la a-z
function startSelect2() {
  $('.select-search').select2({
    theme: "bootstrap",
    sorter: function (data) {
      return data.sort(function (a, b) {
        return a.text < b.text ? -1 : a.text > b.text ? 1 : 0;
      });
    },
  });
}

// Función que llena un combo de tarjetas titular o adicional dentro de un
// formulario e incluye la opción de ambos ambientes
// donde:
// nombreDiv: Corresponde al id del DIV donde se va a dejar el comboBox
// nombreIdCbo: Corresponde al ID y NAME con el que se creará el comboBox
//
function getComboTitAdi(nombreDiv, nombreIdCbo) {
  items = [{ "value": "tit", "text": "Titular" },
  { "value": "adi", "text": "Adicional" }];
  getSelect(nombreIdCbo, items, nombreDiv)
}

// Función que llena un modal general el cual se implementa para
// mostrar alertas como tambien para mostrar los resultados de los
// modulos en una tabla generada de forma automatica.
// donde:
// tipo:  Se encarga de cambiar el color del boton y el fondo de la alerta
//        Ej: "success" para alerta verde o "danger" para alerta roja
// texto: Corresponde al texto que se mostrara en la alerta
// tam:   Corresponde al tamaño del modal Ej: "lg" = largo, "sm" = pequeño
//        "" (texto vacio) = medio. Es un campo opcional que por default es ""
// datos: Corresponde a los datos obtenidos de algun modulo que puede ser
//        cargados en una tabla en el modal Ej:
//        [["nombreColumna1","nombreColumna2",....],["datoColumna1","datoColumna1",....]].
//        Este es un campo opcional si no trae datos el modal se convierte
//        en un modal de alerta por el contrario si los trae se convierte en un
//        modal para entrega de informacion
// habilitar: Habilita botones de descarga y opciones de datable. Por defecto esta en "true",
//        para desactivar setear cualquier otro valor, por ejemplo "false". Esto tabien hace que
//        la tabla quede ordenada en el orden en que se llena.


function cargarDatosModal(tipo, texto, tam = "", datos = "",habilitar="true") {
  console.log("Entrando a cargarDatosModal");
  jQuery('#modalForm').on('hidden.bs.modal', function (e) {
    console.log("Entrando a limpiarModal");
    jQuery(this).removeData('bs.modal');
    jQuery(this).find('.modal-content').empty();
    console.log("Saliendo a limpiarModal");
  })
  $('#modalForm' + tam).val('');
  $('#cuerpoModal' + tam).load("modal");
  setTimeout(function () {
    console.log("Entrando a Timeout");
    $("#btnCerrar").addClass("btn-" + tipo);
    console.log("datos.length="+datos.length);
    if (datos && datos.length > 0) {
      console.log("Entrando a IF");
      $("#divAlert").remove();
      $("#divTabla").removeClass("invisible");
      $('#divTituloTabla').append(texto);
      $("#tableTdd>thead").append("<tr>");

      $.each(datos.shift(), function (index, value) {
        $("#tableTdd>thead>tr").append("<th>" + value + "</th>");
      });
      $("#tableTdd>thead").append("</tr>");
     
      var html = ''
      $.each(datos, function (index, value) {
        html = html + '<tr>';
        $.each(value, function (index, value) {
          html = html + "<td>" + value + "</td>";
        });
        html = html + "</tr>";
      });
      $("#tableTdd>tbody").append(html);
      if (habilitar=="true"){
        initializeDatatables("#tableTdd");
      }
      
      console.log("Saliendo de IF");
    } else {
      console.log("Entrando a ELSE");
      $("#divTabla").remove();
      $("#divAlert").removeClass("invisible");
      $("#divAlert").addClass("alert-" + tipo);
      $('#divCuerpo').append(texto);
      if (tipo == "success") {
        $("#icon").addClass("fa-circle-check");
      } else if (tipo == "info") {
        $("#icon").addClass("fa-circle-info");
      } else {
        $("#icon").addClass("fa-circle-xmark");
        console.log("Saliendo de ELSE")
      }
      
    }
    console.log("Mostrando Modal");
    $('#modalForm' + tam).modal('show');
    console.log("Saliendo  de Timeout");
  }, 1000);
  console.log("Saliendo a cargarDatosModal");
}

// Función que genera un objeto HTML Input text específico para rut.
// nombreIdText: Corresponde al ID y NAME con el que se creará el comboBox
// divTarget: Corresponde al id del DIV donde se va a dejar el comboBox
// cssClass: Estilo a usar, por defecto usa 'form-control'
function getRut(nombreIdText, divTarget, cssClass = 'form-control') {
  txtHtml = '<input type="text" class="' + cssClass +
    '" placeholder="12.345.678-k" id="' + nombreIdText +
    '" name="' + nombreIdText +
    //'" maxlength="12" pattern="\\d{3,8}-[\\d|kK]{1}" title="Este campo solo admite numeros y letra k y punto su largo debe ser de 9 a 12" ' +
    '" maxlength="12" ' +
    'onkeypress="return isNumber(event)"' +
    'oninput="checkRut(this)"' +
    ' required>';
  $("#" + divTarget).append(txtHtml);
}

// Permitir sólo números en el imput
function isNumber(evt) {
  var charCode = evt.which ? evt.which : event.keyCode;
  if (charCode > 31 && (charCode < 48 || charCode > 57) && charCode === 75) return false;
  return true;
}

//Hace la validación del rut
function checkRut(rut) {
  // Obtiene el valor ingresado quitando puntos y guión.
  var valor = cleanRut(rut.value);

  // Divide el valor ingresado en dígito verificador y resto del RUT.
  cuerpo = valor.slice(0, -1);
  dv = valor.slice(-1).toUpperCase();

  // Separa con un Guión el cuerpo del dígito verificador.
  rut.value = formatRut(rut.value);

  // Si no cumple con el mínimo ej. (n.nnn.nnn)
  if (cuerpo.length < 3) {
    rut.setCustomValidity("RUT Incompleto");
    return false;
  }

  // Calcular Dígito Verificador "Método del Módulo 11"
  suma = 0;
  multiplo = 2;

  // Para cada dígito del Cuerpo
  for (i = 1; i <= cuerpo.length; i++) {
    // Obtener su Producto con el Múltiplo Correspondiente
    index = multiplo * valor.charAt(cuerpo.length - i);

    // Sumar al Contador General
    suma = suma + index;

    // Consolidar Múltiplo dentro del rango [2,7]
    if (multiplo < 7) {
      multiplo = multiplo + 1;
    } else {
      multiplo = 2;
    }
  }

  // Calcular Dígito Verificador en base al Módulo 11
  dvEsperado = 11 - (suma % 11);

  // Casos Especiales (0 y K)
  dv = dv == "K" ? 10 : dv;
  dv = dv == 0 ? 11 : dv;

  // Validar que el Cuerpo coincide con su Dígito Verificador
  if (dvEsperado != dv) {
    rut.setCustomValidity("RUT Inválido");
    return false;
  } else {
    rut.setCustomValidity('');
    return true;
  }
}

//Da formaro al rut, poniendo el punto y guion
function formatRut(rut) {
  rut = cleanRut(rut)
  var result = rut.slice(-4, -1) + '-' + rut.substr(rut.length - 1)
  for (var i = 4; i < rut.length; i += 3) {
    result = rut.slice(-3 - i, -i) + '.' + result
  }

  return result
}

//Función que limpia el rut
function cleanRut(rut) {
  return typeof rut === 'string'
    ? rut.replace(/^0+|[^0-9kK]+/g, '').toUpperCase()
    : ''
}


//Divide el rut en rut y rv, quitando los puntos
//Rerorna un arreglo donde
//arreglo[0] = Corresponde al rut
//arreglo[1] = Corresponde al dv
function separarsRut(rut_completo) {
  var rut = rut_completo.replaceAll(".", "");
  var arreglo = rut.split('-');
  return arreglo;
}


// Función que completa con espacios a la izquierda el largo de una variable
// value: El valor al que necesita agregar espacios a la izquierda
// length: largo de la variable que necesita tener 
// Ejemplo : para completar los convenios de las empresas estos tienen un largo de 10 
//           por lo que si tenermos el convenio 234 para completar se tendria que llamar de la siguiente forma
//           PadLeftBlanco('234',10);
//           esto retornara el valor '       234'

function PadLeftBlanco(value, length) {
  return (value.toString().length < length) ? PadLeftBlanco(" " + value, length) :
    value;
}

/**
 * Convierte un texto de la forma 2017-01-10 a la forma
 * 10/01/2017
 *
 * @param {string} texto Texto de la forma 2017-01-10
 * @return {string} texto de la forma 10-01-2017
 *
 */
function formatoFechaDDMMYYYY(texto) {
  return texto.replace(/^(\d{4})-(\d{2})-(\d{2})$/g, '$3-$2-$1');
}

/**
 * Reemplaza saltos de linea en un text
 *
 * @param {string} texto Texto de la forma 
 * @return {string} texto de la forma 
 *
 */
function reemplatarSaltos(texto) {
  return texto.replace(/(\r\n|\n|\r)/gm, " ");
}
function initializeDatatables(id) {
  $(id).DataTable({
    language: {
      "decimal": "",
      "emptyTable": "No hay información",
      "info": "Mostrando _START_ a _END_ de _TOTAL_ Entradas",
      "infoEmpty": "Mostrando 0 to 0 of 0 Entradas",
      "infoFiltered": "(Filtrado de _MAX_ total entradas)",
      "infoPostFix": "",
      "thousands": ",",
      "lengthMenu": "Mostrar _MENU_ Entradas",
      "loadingRecords": "Cargando...",
      "processing": "Procesando...",
      "search": "Buscar:",
      "zeroRecords": "Sin resultados encontrados",
      "paginate": {
        "first": "Primero",
        "last": "Ultimo",
        "next": "Siguiente",
        "previous": "Anterior"
      }
    },
    scrollCollapse: true,
    paging: false,
    dom: 'Bfrtip',
    buttons: [
      'copyHtml5',
      'excelHtml5',
      'csvHtml5',
    ]
  });
}
function disabledBtn(){
  $("#loading").show();
  $(':input[type="submit"]').prop('disabled', true);
}
function enabledBtn(){
  $("#loading").hide();
  $(":submit").removeAttr("disabled");
}

function fechaActual(){
  var fecha = new Date();
  var retorno = fecha.toJSON().slice(0,10);
  return retorno;
}

function getComboDireccion(nombreDiv, nombreIdCbo) {
  items = [{ "value": "D", "text": "Direcci&oacute;n" },
           { "value": "7", "text": "email" },
           { "value": "8", "text": "Celular" },
           { "value": "9", "text": "otro" }
          ];
  getSelect(nombreIdCbo, items, nombreDiv)
}

function getComboCelulas(usuario,nombreDiv, nombreIdCbo) {
  var url = host+"/btdm/cns_usuario_celula";
  var data = { usuario   : usuario };
  jsonData = JSON.stringify(data);
  $.ajax({
    type: "POST",
    dataType: "json",
    url: url,
    data: jsonData,
    contentType: "application/json; charset=UTF-8",
    cache: false,
    processData:false,
    beforeSend: function() {},
    success: function(data){
      var datos = [];
      $.each(data.data, function (key, base) {
        datos.push({ value: key[0], text: base[0] });
      });
      console.log("datos.length="+datos.length);
      getSelect(nombreIdCbo, datos, nombreDiv);
      if(datos.length != 0){
        //Se agrega el combo con las opciones de usuario
        //getSelect(nombreIdCbo, datos, nombreDiv);
      }
      else{
        //cargarDatosModal("danger","Su nombre de usuario no posee celula asociada. Favor contactar al equipo TDM.");
        alert("Su nombre de usuario no posee celula asociada. Favor contactar al equipo TDM.")
        //location.href = "/";
      }
    },
    error: function( jqXhr, textStatus, errorThrown ){
      $("#loading").hide();
      cargarDatosModal("danger","Ha ocurrido un error inesperado al buscar celula asociada al usuario. "+
                                "Favor contactar al equipo TDM.");
    },
    timeout: 150000
  });
}


function error_unauthorized(){
  console.log("UNAUTHORIZED [401].");
  $('#mdl-401').modal('show');
}

//funcion que se encarga de validar si el mail ingresado tiene el formato corporativo @bci.cl o @externos.bci.cl
//se debe enviar el ID del campo donde va a ir ingresadi el mail.
function comprobarMailCorporativo(idcampo) {
  var mensaje = "";
  const reg = /^[a-zA-Z0-9._%+-]+@(?:externos\.)?bci\.cl$/;

  if ((!$('#'+idcampo).val().toLowerCase().trim().match(reg))) {
    mensaje = "El mail ingresado no es valido";
  } 
  
  // mostrar/resetear mensaje (el mensaje se resetea poniendolo a "")
  document.getElementById(idcampo).setCustomValidity(mensaje);
}

// Variable global para almacenar instancias de DataTables
let tablasDataTable = {};

function cargartabla_listadoevaluaciones(titulos, orden, data) {
    console.log("llega carga data");

    const $cabeceratabla = document.querySelector("#cabeceratabla");
    const $cuerpotabla = document.querySelector("#cuerpotabla");

    // Limpiar cabecera y cuerpo
    $cabeceratabla.innerHTML = "";
    $cuerpotabla.innerHTML = "";

    // Si no hay data o es vacía, se sale
    if (!data || data.length === 0) return;

    // Coloca títulos
    const $trCabecera = document.createElement("tr");
    for (let j = 0; j < titulos.length; j++) {
        const $tdtitulo = document.createElement("th");
        $tdtitulo.textContent = titulos[j];
        $trCabecera.appendChild($tdtitulo);
    }
    $cabeceratabla.appendChild($trCabecera);

    // Carga los datos de acuerdo al orden de titulos
    data.forEach(item => {
        const $datos = document.createElement("tr");
        for (let j = 0; j < orden.length; j++) {
            const $valor = document.createElement("td");
            const campo = orden[j];
            $valor.textContent = item[campo] !== undefined ? item[campo] : '';
            $datos.appendChild($valor);
        }
        $cuerpotabla.appendChild($datos);
    });

    // Inicializa DataTable sobre la tabla con ID miTabla
    $(document).ready(function () {
        $('#miTabla').DataTable({
            dom: 'Bfrtip',
            buttons: ['copy', 'csv', 'excel', 'pdf', 'print']
        });
    });
}

function initializeDatatable_tabla(idtabla)
{
   console.log("inicializar initializeDatatablesListados");
   console.log(idtabla);

  $(idtabla).DataTable({
    scrollX: true,
    scrollY: 500,
    destroy: true,
    retrieve: true,
    stateSave: true,    
    dom: 'Bfrtip',
  
    language: {
      decimal: "",
      emptyTable: "No hay información",
      info: "Mostrando _START_ a _END_ de _TOTAL_ Entradas",
      infoEmpty: "Mostrando 0 to 0 of 0 Entradas",
      infoFiltered: "(Filtrado de _MAX_ total entradas)",
      infoPostFix: "",
      thousands: ",",
      lengthMenu: "Mostrar _MENU_ Entradas",
      loadingRecords: "Cargando...",
      processing: "Procesando...",
      search: "Buscar:",
      zeroRecords: "Sin resultados encontrados",
      paginate: {
        first: "Primero",
        last: "Ultimo",
        next: "Siguiente",
        previous: "Anterior",
      },
    },
  });
}


function cargaTablaSolicitudes(recarga = false) {

  $.ajax({
    type: "POST",
    dataType: "json",
    headers: { Authorization: "Bearer " + token },
    url: host + "/solicitudes/consultar_solicitudes_existentes",
    contentType: "application/json; charset=UTF-8",
    cache: false,
    processData:false,
    beforeSend: function () {
      //MOSTRAR EL GIF DE CARGA 

    },
    success: function (data) {
      console.log("IMPRIME DATA QUE TRAE LOS TICKET")
      console.log(data)
      if (data.data.length > 0) {
        carga_data_solicitudes(data.data, recarga);
        $(document).ready(function () {
          initializeDatatablesHistoricas("#dtHorizontalVerticalExample");
          $(".dataTables_length").addClass("bs-select");
        });
      } else {
        cargarDatosModal(
          "danger",
          "Ocurrio un error inesperado por favor vuelva a intentar y si el error persiste contacte a equipoTDM"
        );
      }
    },
    error: function (jqXhr, textStatus, errorThrown) {
      cargarDatosModal(
        "danger",
        "Ha ocurrido un error inesperado. Su solicitud no ha sido realizada!!"
      );
    },
    timeout: 360000,
  });
}

function cargaTablaHistoricoSolicitudes(recarga = false) {

  $.ajax({
    type: "POST",
    dataType: "json",
    headers: { Authorization: "Bearer " + token },
    url: host + "/solicitudes/consultar_historico_solicitudes_existentes",
    contentType: "application/json; charset=UTF-8",
    cache: false,
    processData:false,
    beforeSend: function () {
      //MOSTRAR EL GIF DE CARGA 

    },
    success: function (data) {
      console.log("IMPRIME DATA QUE TRAE LOS TICKET")
      console.log(data)
      if (data.data.length > 0) {
        carga_data_solicitudes(data.data, recarga);
        $(document).ready(function () {
          initializeDatatablesHistoricas("#dtHorizontalVerticalExample");
          $(".dataTables_length").addClass("bs-select");
        });
      } else {
        cargarDatosModal(
          "danger",
          "Ocurrio un error inesperado por favor vuelva a intentar y si el error persiste contacte a equipoTDM"
        );
      }
    },
    error: function (jqXhr, textStatus, errorThrown) {
      cargarDatosModal(
        "danger",
        "Ha ocurrido un error inesperado. Su solicitud no ha sido realizada!!"
      );
    },
    timeout: 360000,
  });
}

function cargaTablaMisSolicitudes(recarga = false) {

  $.ajax({
    type: "POST",
    dataType: "json",
    headers: { Authorization: "Bearer " + token },
    url: host + "/solicitudes/consultar_mis_solicitudes_existentes",
    contentType: "application/json; charset=UTF-8",
    cache: false,
    processData:false,
    beforeSend: function () {
      //MOSTRAR EL GIF DE CARGA 

    },
    success: function (data) {
      console.log("IMPRIME DATA QUE TRAE LOS TICKET")
      console.log(data)
      if (data.data.length > 0) {
        carga_data_mis_solicitudes(data.data, recarga);
        $(document).ready(function () {
          initializeDatatablesHistoricas("#dtHorizontalVerticalExample");
          $(".dataTables_length").addClass("bs-select");
        });
      } else {
        cargarDatosModal(
          "danger",
          "Ocurrio un error inesperado por favor vuelva a intentar y si el error persiste contacte a equipoTDM"
        );
      }
    },
    error: function (jqXhr, textStatus, errorThrown) {
      cargarDatosModal(
        "danger",
        "Ha ocurrido un error inesperado. Su solicitud no ha sido realizada!!"
      );
    },
    timeout: 360000,
  });
}

//FUNCION ENCARGADA DE CARGAR LA DATA en la tabla de solicitudes
function carga_data_solicitudes(data, recarga = false) {

  console.log("llega carga data solicitudes");
  const $cabeceraTabla = document.querySelector("#cabeceraTabla");
  const $cuerpoTabla = document.querySelector("#cuerpoTabla");

  for (i = 0; i < data.length; i++) {
    //si es igual a 0 es la cabecera
    if (i == 0 && !recarga) {
      console.log(" entra if i == 0 && !recarga")
      const $tr = document.createElement("tr");
      // Creamos el <td> de nombre y lo adjuntamos a tr
      let $tdIDSolicitud = document.createElement("th");
      $tdIDSolicitud.textContent = data[i][0]; // el textContent del td es el nombre
      $tr.appendChild($tdIDSolicitud);
      // El td de precio
      let $tdFechaCreacion= document.createElement("th");
      $tdFechaCreacion.textContent = data[i][1];
      $tr.appendChild($tdFechaCreacion);
      // El td de precio
      let $tdAmbiente = document.createElement("th");
      $tdAmbiente.textContent = data[i][2];
      $tr.appendChild($tdAmbiente);
      // El td de precio
      let $tdResumen = document.createElement("th");
      $tdResumen.textContent = data[i][3];
      $tr.appendChild($tdResumen);
      // El td de precio
      let $tdDetalle = document.createElement("th");
      $tdDetalle.textContent = data[i][4];
      $tr.appendChild($tdDetalle);
      // El td de precio
      let $tdEstado = document.createElement("th");
      $tdEstado.textContent = data[i][5];
      $tr.appendChild($tdEstado);
      // El td de precio
      let $tdSolicitante = document.createElement("th");
      $tdSolicitante.textContent = data[i][6];
      $tr.appendChild($tdSolicitante);
       // El td de precio
       let $tdResolutor = document.createElement("th");
       $tdResolutor.textContent = data[i][7];
       $tr.appendChild($tdResolutor);
     
      // Finalmente agregamos el <tr> al cuerpo de la tabla
      $cabeceraTabla.appendChild($tr);
      
      let $thAccion = document.createElement("th");
      $thAccion.textContent =
        "Acciones\u00A0\u00A0\u00A0\u00A0\u00A0\u00A0\u00A0\u00A0\u00A0\u00A0\u00A0\u00A0\u00A0\u00A0\u00A0\u00A0";
      $tr.appendChild($thAccion);
      // Y el ciclo se repite hasta que se termina de recorrer todo el arreglo
    } else if (i != 0) {
      const $tr = document.createElement("tr");
      // Creamos el <td> de nombre y lo adjuntamos a tr
      let $tdIDSolicitud = document.createElement("td");
      $tdIDSolicitud.textContent = data[i][0]; // el textContent del td es el nombre
      $tr.appendChild($tdIDSolicitud);
      // El td de precio
      let $tdFechaCreacion = document.createElement("td");
      $tdFechaCreacion.textContent = data[i][1];
      $tr.appendChild($tdFechaCreacion);
      // El td de precio
      let $tdAmbiente = document.createElement("td");
      $tdAmbiente.textContent = data[i][2];
      $tr.appendChild($tdAmbiente);
      // El td de precio
      let $tdResumen = document.createElement("td");
      $tdResumen.textContent = data[i][3];
      $tr.appendChild($tdResumen);
      // El td de precio
      let $tdDetalle = document.createElement("td");
      $tdDetalle.textContent = data[i][4];
      $tr.appendChild($tdDetalle);
       // El td del código
       let $tdEstado = document.createElement("td");
       $tdEstado.textContent = data[i][5];
       $tr.appendChild($tdEstado);
       // El td del código
       let $tdSolicitante = document.createElement("td");
       $tdSolicitante.textContent = data[i][6];
       $tr.appendChild($tdSolicitante);
       // El td del código
       let $tdResolutor = document.createElement("td");
       $tdResolutor.textContent = data[i][7];
       $tr.appendChild($tdResolutor);
              
      // El td del accion
      let $tdAccion = document.createElement("td");
      let espacio = document.createElement("I");
      espacio.textContent = " ";
      
      if(data[i][5] == 'Ingresado'){
        //creo el boton editar
        var btnconfirmar = document.createElement("button");
        btnconfirmar.className = "btn btn-success btn-circle";
        btnconfirmar.id = "Asignar";
        btnconfirmar.title = "Asignarme solicitud";
        btnconfirmar.name = data[i][0];
        var imaconfir = document.createElement("I");
        imaconfir.className = "fa-regular fa-circle-check";
        btnconfirmar.appendChild(imaconfir);

        //creo el boton editar
        var btneditar = document.createElement("button");
        btneditar.className = "btn btn-danger btn-circle";
        btneditar.id = "Rechazar";
        btneditar.title = "Rechazar Solicitud";
        btneditar.name = data[i][0];
        var imaedit = document.createElement("I");
        imaedit.className = "fa-regular fa-circle-xmark";
        btneditar.appendChild(imaedit);

        $tdAccion.append(btnconfirmar);
        $tdAccion.append(espacio);
        $tdAccion.append(btneditar);
        $tdAccion.append(espacio);
      }else if(data[i][5] == 'En Proceso'){
        //creo el boton Eliminar
        var btneliminar = document.createElement("button");
        btneliminar.className = "btn btn-dark btn-circle";
        btneliminar.id = "Finalizar";
        btneliminar.title = "Cerrar Solicitud";
        btneliminar.name = data[i][0];
        var imaeli = document.createElement("I");
        imaeli.className = "fa-regular fa-floppy-disk";
        btneliminar.appendChild(imaeli);
        $tdAccion.append(btneliminar);

        var btnconfirmar = document.createElement("button");
        btnconfirmar.className = "btn btn-warning btn-circle";
        btnconfirmar.id = "AsignarUsuario";
        btnconfirmar.title = "Asignar a usuario";
        btnconfirmar.name = data[i][0];
        var imaconfir = document.createElement("I");
        imaconfir.className = "fa-regular fa-user";
        btnconfirmar.appendChild(imaconfir);
        $tdAccion.append(btnconfirmar);
        
      }else if(data[i][5] == 'Resuelto' || data[i][5] == 'Rechazado'){
        //creo el boton Eliminar
        var btneliminar = document.createElement("button");
        btneliminar.className = "btn btn-dark btn-circle";
        btneliminar.id = "Detalle";
        btneliminar.title = "Detalle Solicitud";
        btneliminar.name = data[i][0];
        var imaeli = document.createElement("I");
        imaeli.className = "fa-solid fa-eye";
        btneliminar.appendChild(imaeli);
        $tdAccion.append(btneliminar);
      }
      else if(data[i][5] == 'Pendiente de Usuario'){
        //creo el boton Eliminar
        var btneliminar = document.createElement("button");
        btneliminar.className = "btn btn-secondary btn-circle";
        btneliminar.id = "Finalizar";
        btneliminar.title = "Cerrar Solicitud";
        btneliminar.name = data[i][0];
        var imaeli = document.createElement("I");
        imaeli.className = "fa-regular fa-floppy-disk";
        btneliminar.appendChild(imaeli);
        $tdAccion.append(btneliminar);
        
      }
      else if(data[i][5] == 'Editado'){
        //creo el boton Eliminar
        var btneliminar = document.createElement("button");
        btneliminar.className = "btn btn-dark btn-circle";
        btneliminar.id = "Finalizar";
        btneliminar.title = "Cerrar Solicitud";
        btneliminar.name = data[i][0];
        var imaeli = document.createElement("I");
        imaeli.className = "fa-regular fa-floppy-disk";
        btneliminar.appendChild(imaeli);
        $tdAccion.append(btneliminar);
        
      }
      //
      $tr.appendChild($tdAccion);
      // Finalmente agregamos el <tr> al cuerpo de la tabla
      $cuerpoTabla.appendChild($tr);
      // Y el ciclo se repite hasta que se termina de recorrer todo el arreglo
    }
  }
}

//FUNCION ENCARGADA DE CARGAR LA DATA en la tabla de solicitudes
function carga_data_mis_solicitudes(data, recarga = false) {
  console.log("llega carga data solicitudes");
  const $cabeceraTabla = document.querySelector("#cabeceraTabla");
  const $cuerpoTabla = document.querySelector("#cuerpoTabla");

  for (i = 0; i < data.length; i++) {
    //si es igual a 0 es la cabecera
    if (i == 0 && !recarga) {
      console.log(" entra if i == 0 && !recarga")
      const $tr = document.createElement("tr");
      // Creamos el <td> de nombre y lo adjuntamos a tr
      let $tdIDSolicitud = document.createElement("th");
      $tdIDSolicitud.textContent = data[i][0]; // el textContent del td es el nombre
      $tr.appendChild($tdIDSolicitud);
      // El td de precio
      let $tdFechaCreacion= document.createElement("th");
      $tdFechaCreacion.textContent = data[i][1];
      $tr.appendChild($tdFechaCreacion);
      // El td de precio
      let $tdAmbiente = document.createElement("th");
      $tdAmbiente.textContent = data[i][2];
      $tr.appendChild($tdAmbiente);
      // El td de precio
      let $tdResumen = document.createElement("th");
      $tdResumen.textContent = data[i][3];
      $tr.appendChild($tdResumen);
      // El td de precio
      let $tdDetalle = document.createElement("th");
      $tdDetalle.textContent = data[i][4];
      $tr.appendChild($tdDetalle);
      // El td de precio
      let $tdEstado = document.createElement("th");
      $tdEstado.textContent = data[i][5];
      $tr.appendChild($tdEstado);
      // El td de precio
      let $tdSolicitante = document.createElement("th");
      $tdSolicitante.textContent = data[i][6];
      $tr.appendChild($tdSolicitante);
       // El td de precio
       let $tdResolutor = document.createElement("th");
       $tdResolutor.textContent = data[i][7];
       $tr.appendChild($tdResolutor);
     
      // Finalmente agregamos el <tr> al cuerpo de la tabla
      $cabeceraTabla.appendChild($tr);
      
      let $thAccion = document.createElement("th");
      $thAccion.textContent =
        "Acciones\u00A0\u00A0\u00A0\u00A0\u00A0\u00A0\u00A0\u00A0\u00A0\u00A0\u00A0\u00A0\u00A0\u00A0\u00A0\u00A0";
      $tr.appendChild($thAccion);
      // Y el ciclo se repite hasta que se termina de recorrer todo el arreglo
    } else if (i != 0) {
      const $tr = document.createElement("tr");
      // Creamos el <td> de nombre y lo adjuntamos a tr
      let $tdIDSolicitud = document.createElement("td");
      $tdIDSolicitud.textContent = data[i][0]; // el textContent del td es el nombre
      $tr.appendChild($tdIDSolicitud);
      // El td de precio
      let $tdFechaCreacion = document.createElement("td");
      $tdFechaCreacion.textContent = data[i][1];
      $tr.appendChild($tdFechaCreacion);
      // El td de precio
      let $tdAmbiente = document.createElement("td");
      $tdAmbiente.textContent = data[i][2];
      $tr.appendChild($tdAmbiente);
      // El td de precio
      let $tdResumen = document.createElement("td");
      $tdResumen.textContent = data[i][3];
      $tr.appendChild($tdResumen);
      // El td de precio
      let $tdDetalle = document.createElement("td");
      $tdDetalle.textContent = data[i][4];
      $tr.appendChild($tdDetalle);
       // El td del código
       let $tdEstado = document.createElement("td");
       $tdEstado.textContent = data[i][5];
       $tr.appendChild($tdEstado);
       // El td del código
       let $tdSolicitante = document.createElement("td");
       $tdSolicitante.textContent = data[i][6];
       $tr.appendChild($tdSolicitante);
       // El td del código
       let $tdResolutor = document.createElement("td");
       $tdResolutor.textContent = data[i][7];
       $tr.appendChild($tdResolutor);
              
      // El td del accion
      let $tdAccion = document.createElement("td");
      let espacio = document.createElement("I");
      espacio.textContent = " ";
      
      if(data[i][5] == 'Resuelto'){
        //creo el boton Eliminar
        var btneliminar = document.createElement("button");
        btneliminar.className = "btn btn-dark btn-circle";
        btneliminar.id = "Detalle";
        btneliminar.title = "Detalle Solicitud";
        btneliminar.name = data[i][0];
        var imaeli = document.createElement("I");
        imaeli.className = "fa-solid fa-eye";
        btneliminar.appendChild(imaeli);
        $tdAccion.append(btneliminar);

      } else if(data[i][5] == 'Pendiente de Usuario'){
  
        var btneliminar = document.createElement("button");
        btneliminar.className = "btn btn-success btn-circle";
        btneliminar.id = "EditarUsuario";
        btneliminar.title = "Editar Solicitud";
        btneliminar.name = data[i][0];
        var imaeli = document.createElement("I");
        imaeli.className = "fa-solid fa-user-pen";
        btneliminar.appendChild(imaeli);
        $tdAccion.append(btneliminar);
        
      }



      //
      $tr.appendChild($tdAccion);
      // Finalmente agregamos el <tr> al cuerpo de la tabla
      $cuerpoTabla.appendChild($tr);
      // Y el ciclo se repite hasta que se termina de recorrer todo el arreglo
    }
  }
}

//aquiii
function initializeDatatablesListados(id) {
  console.log("inicializar initializeDatatablesListados");
  $(id).DataTable({
    scrollX: true,
    scrollY: 500,
    destroy: true,
    retrieve: true,
    stateSave: true,    
    dom: 'Bfrtip',
    buttons: [
        'csv', 'excel'
    ],
    language: {
      decimal: "",
      emptyTable: "No hay información",
      info: "Mostrando _START_ a _END_ de _TOTAL_ Entradas",
      infoEmpty: "Mostrando 0 to 0 of 0 Entradas",
      infoFiltered: "(Filtrado de _MAX_ total entradas)",
      infoPostFix: "",
      thousands: ",",
      lengthMenu: "Mostrar _MENU_ Entradas",
      loadingRecords: "Cargando...",
      processing: "Procesando...",
      search: "Buscar:",
      zeroRecords: "Sin resultados encontrados",
      paginate: {
        first: "Primero",
        last: "Ultimo",
        next: "Siguiente",
        previous: "Anterior",
      },
    },
  });


}
function initializeDatatablesHistoricas(id) {
  console.log("inicializar dt");
  $(id).DataTable({
    scrollX: true,
    scrollY: 500,
    destroy: true,
    retrieve: true,
    stateSave: true,    
    dom: 'Bfrtip',
    buttons: [
        'csv', 'excel'
    ],
    language: {
      decimal: "",
      emptyTable: "No hay información",
      info: "Mostrando _START_ a _END_ de _TOTAL_ Entradas",
      infoEmpty: "Mostrando 0 to 0 of 0 Entradas",
      infoFiltered: "(Filtrado de _MAX_ total entradas)",
      infoPostFix: "",
      thousands: ",",
      lengthMenu: "Mostrar _MENU_ Entradas",
      loadingRecords: "Cargando...",
      processing: "Procesando...",
      search: "Buscar:",
      zeroRecords: "Sin resultados encontrados",
      paginate: {
        first: "Primero",
        last: "Ultimo",
        next: "Siguiente",
        previous: "Anterior",
      },
    },
  });
  //ASIGNA ID AL INPUT SERACH PARA DESPUES GURDAR EL VALOR INGRESADO
  $('#dtHorizontalVerticalExample_filter label input').attr('id', 'id_search');
  //$('#dtHorizontalVerticalExample_filter label input').attr('value', 'jona');

}


function limpiaDatables(datables,tbody){
  $(datables).dataTable().fnDestroy();
  $(tbody).empty();
  console.log("Se limpia la data");
}