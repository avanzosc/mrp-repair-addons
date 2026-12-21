.. image:: https://img.shields.io/badge/licence-AGPL--3-blue.svg
   :target: http://www.gnu.org/licenses/agpl-3.0-standalone.html
   :alt: License: AGPL-3

===================
Repair Order Reopen
===================

* In repair orders in "Repaired" status, new button "Reopen Repair", which takes
  the repair order back to "Under Repair" so that it can be corrected.
* The parts that were consumed keep their quantity and their stock move. If the
  done quantity is changed, only the difference is moved in the stock.
* The parts that were cancelled because they had no done quantity can be edited
  again. They are restored with the done quantity at 0.
* New parts can be added.
* When the repair is ended again, only the changes are processed.
* A repair order cannot be reopened if its parts are already invoiced.
* In repair orders, new filter "Reopened".
* To see the button, the user must be in the new group "Reopen repaired repair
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
