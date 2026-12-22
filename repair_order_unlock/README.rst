.. image:: https://img.shields.io/badge/licence-AGPL--3-blue.svg
   :target: http://www.gnu.org/licenses/agpl-3.0-standalone.html
   :alt: License: AGPL-3

===================
Repair Order Unlock
===================

* In repair orders in "Repaired" status, new buttons "Unlock" and "Lock", as in the
  pickings. The repair order stays in "Repaired" status.
* When the repair order is unlocked, the done quantity of its parts can be changed.
  Only the difference is moved in the stock.
* The parts that were cancelled because they had no done quantity are in progress
  again, so they can be edited. New parts can be added too.
* When the repair order is locked, the parts in progress with done quantity are done,
  and the ones without done quantity are cancelled again.
* In repair orders, new filter "Unlocked".
* To see the buttons, the user must be in the new group "Unlock repaired repair
  orders".

Bug Tracker
===========

Bugs are tracked on `GitHub Issues
<https://github.com/avanzosc/mrp-repair-addons/issues>`_. In case of trouble,
please check there if your issue has already been reported. If you spotted it
first, help us smash it by providing detailed and welcomed feedback.

Credits
=======

Contributors
------------

* Ana Juaristi <anajuaristi@avanzosc.es>
* Lucía Echeverría <luciaecheverria@avanzosc.es>

Do not contact contributors directly about support or help with technical issues.
