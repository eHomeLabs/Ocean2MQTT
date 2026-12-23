## Français

Les prises et relais D2-01 conservent leur dernier état connu jusqu’au retour radio du canal concerné. Sans confirmation après 300 ms, Ocean2MQTT interroge le module et attend jusqu’à une seconde. Après trois envois au maximum, une erreur signale tout ordre non confirmé.

Un nouvel ordre sur le même canal annule les relances précédentes. Une sortie avec minuterie configurée reçoit un seul ordre pour éviter de redémarrer la temporisation. Le fil pilote et les volets restent inchangés.

## English

D2-01 switches and plugs keep their last known state until the channel reports back. Without confirmation within 300 ms, Ocean2MQTT queries the device and waits up to one second. Unconfirmed commands raise an error after at most three sends.

A newer command on the same channel supersedes pending retries. Configured timers limit commands to one send. Pilot wire and shutter controls are unchanged.
