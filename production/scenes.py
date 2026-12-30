"""The choice 6 order from harness_targets.json. The descriptions refer to the local station fixtures."""
ROWS=[
 ('prekey','Pre-key checks','Check both station cores and validate their service tables before sending.'),
 ('scan-cleanup','Scanner cleanup','Recover the scan plan after an interrupted service test.'),
 ('fresh-gangleri','Prepare station A','Start a fresh local station with a simulated FT-897D and a separate keying service.'),
 ('fresh-har','Prepare station B','Start the second station with the simulated radio head and check its service address.'),
 ('t2-both','Paired readiness','Read both call signs and verify that each modem is receiving packets.'),
 ('frontend','Radio front end','Read the simulated radio, apply a correction and check the readback.'),
 ('t3','Message and receipt','Send a message, return a station receipt and repeat in the opposite direction.'),
 ('ale','ALE reply windows','Place an automatic link call, exchange data and check the return windows in both directions.'),
 ('standing','Automatic receipt','Grant automatic receipts on the receiving station and exchange messages in both directions.'),
 ('emcon','Emission control','Apply emission control and check which automatic actions the station can still take.'),
 ('rlsu','Robust link setup','Use the 3G modem to establish the link and test delivery in both directions.'),
 ('follow-on','Follow-on channels','Set up the link on the calling channel and move traffic to the assigned channel.'),
 ('voice','Digital voice','Compare the original voice, the modem signal and the decoded Codec2 700C speech in both directions.'),
 ('scan-services','Worked services','Change the services in Settings, check the new list and restore the original selection.'),
 ('word-label','Channel labels','Check how the scanner and controller record the channel of each received ALE word.'),
 ('payload-modes','Payload modes','Use station A’s own receiver to check each configured numeric mode in Compose.'),
 ('tx-read','Transmit status','Read the radio status while the simulated station is in receive mode.'),
 ('collective','Collective calls','Compare a group call, an AnyCall and a receive-only AllCall.'),
 ('key-order','Controller authority','Check which requests the keying service accepts from a station controller.'),
 ('air-steps','Transmit interlocks','Run the bench, push-to-talk and first transmission checks on a simulated station.'),
 ('lqa-poll','Link quality polling','Compare channel quality, add noise and check the channel selected for a call.'),
 ('lqa-service','Link quality by service','Check that a station heard on one service is scored under that service alone.')]
TAKES={1:'setup',3:'setup',4:'setup',5:'setup',6:'setup',7:'roundtrip',8:'windows',9:'grant',10:'emcon',11:'radio',12:'traffic',13:'speech',14:'scan',16:'payload',17:'status',18:'group',21:'quality',22:'lqa'}
# A card lists only checks backed by the named fixture's successful unittest report.
CARDS={
2:[('scan_services_leg','Restore the scan plan',[
('Interrupted run','Remove the temporary test service before another run starts.'),
('Station state','Check that the original set of worked services returns.'),
('Recovery failure','Flag a kiosk that fails to restore the configuration.')])],
14:[('scan_services_leg','Follow the scan plan',[
('Service off','Check that its channels leave the simulated scan.'),
('Service on','Match the restored channels to the previous plan.'),
('No scanner','Report when the station cannot run the scan check.')])],
15:[('word_label_leg','Read the word logs',[
('Channel present','Accept a word with a channel in the service table.'),
('Missing label','Identify the receiver engine that left the channel blank.'),
('Wrong service','Reject a label outside the service’s channel table.')])],
17:[('tx_read_leg','Read the status replies',[
('Receive state','Read the simulated FT-897D replies through a local socket.'),
('Silent command','Check the expected response when opcode 10 stays silent.'),
('Inconsistent data','Flag replies that disagree with the expected receive state.')])],
19:[('key_order_leg','Check the order path',[
('Read the state','Confirm the simulated station is idle before the check.'),
('Direct orders','Check that the service refuses orders outside the controller.'),
('Read back','Check that the transmit lines stay low.')]),
('gale_key','Verify the keying service',[
('Controller request','A request from the designated controller clears the first check.'),
('Other processes','The service refuses an order from an unrelated process.'),
('Stop request','Status, revoke and unkey remain available.')])],
20:[('air_steps_leg','Check the bench sequence',[
('Dummy load','Refuse a bench key when the dummy load is unconfirmed.'),
('Push-to-talk','Check the simulated line and release after a failed key.'),
('First transmission','Verify that a recorded first step cannot run twice.')]),
('step0_keyed','Verify the keyed steps',[
('Bench station','Follow the simulated station through its bench checks.'),
('Step records','Read the station’s recorded results after each step.'),
('Scope','The test fixture has no physical antenna or radio output.')])],
22:[('lqa_service_leg','Keep the scores separate',[
('Per-service read','Compare each service’s records with the combined list.'),
('Station identity','Look for the peer in the service that carried its call.'),
('Shared channel','Check that a second service cannot inherit the first score.')])]
}
def fname(i):return f'{i:02d}-'+ROWS[i-1][0]
