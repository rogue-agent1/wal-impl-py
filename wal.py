import json,os,time
class WAL:
    def __init__(self,path='/tmp/test_wal.log'):
        self.path=path; self.entries=[]; self.sequence=0
        if os.path.exists(path):
            with open(path) as f:
                for line in f:
                    entry=json.loads(line); self.entries.append(entry)
                    self.sequence=max(self.sequence,entry['seq'])
    def append(self,operation,data):
        self.sequence+=1
        entry={'seq':self.sequence,'op':operation,'data':data,'ts':time.time()}
        self.entries.append(entry)
        with open(self.path,'a') as f: f.write(json.dumps(entry)+'\n')
        return self.sequence
    def replay(self,from_seq=0):
        return [e for e in self.entries if e['seq']>from_seq]
    def truncate(self,up_to_seq):
        self.entries=[e for e in self.entries if e['seq']>up_to_seq]
        with open(self.path,'w') as f:
            for e in self.entries: f.write(json.dumps(e)+'\n')
    def close(self):
        if os.path.exists(self.path): os.remove(self.path)
if __name__=="__main__":
    wal=WAL('/tmp/test_wal_demo.log')
    s1=wal.append('INSERT',{'id':1,'name':'Alice'})
    s2=wal.append('INSERT',{'id':2,'name':'Bob'})
    s3=wal.append('UPDATE',{'id':1,'name':'Alice2'})
    assert len(wal.replay())==3
    assert len(wal.replay(from_seq=s1))==2
    wal.truncate(s2)
    assert len(wal.entries)==1
    wal.close()
    print(f"WAL: 3 ops, replay, truncate all working")
    print("All tests passed!")
