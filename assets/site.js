(function(){
  var input = document.getElementById('site-search');
  if(!input) return;
  var cards = Array.prototype.slice.call(document.querySelectorAll('.card[data-title]'));
  input.addEventListener('input', function(){
    var q = input.value.trim().toLowerCase();
    cards.forEach(function(c){
      var t = (c.getAttribute('data-title')||'') + ' ' + (c.getAttribute('data-section')||'');
      c.style.display = (!q || t.toLowerCase().indexOf(q) !== -1) ? '' : 'none';
    });
  });
})();
