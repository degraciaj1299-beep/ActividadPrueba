function confirmarEliminar(nombre) {
return window.confirm(
`¿Eliminar al usuario "${nombre}"?\nEsta acción no se puede deshacer.`
);
}


function togglePwd(element) {
var passwordField = document.getElementById(element);
  var toggleButton = this; // event.target refers to the button that was clicked

  if (passwordField.type === "password") {
    passwordField.type = "text";
    toggleButton.textContent = "Hide Password";
  } else {
    passwordField.type = "password";
    toggleButton.textContent = "Show Password";
  }
    
}