import sys, json, datetime
phase, cyc, result = sys.argv[1], int(sys.argv[2]), sys.argv[3]
block = sys.argv[4] if len(sys.argv)>4 else ""
json.dump({"lane":"lane-sonnet","phase":phase,"cycle":cyc,"last_result":result,"updated":datetime.datetime.now().isoformat(timespec='seconds')}, open("STATUS.json","w"))
if block:
    open("ITERATIONS.md","a").write(block.strip()+"\n\n")
