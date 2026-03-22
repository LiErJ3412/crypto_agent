for i in range(665):
    flaag = self.flaag_of_work()
    if flaag:
        counts += 1
        self.send(f"correct:{counts}".encode())
    else:
        self.send("incorrect".encode())
    if counts == 665:
        self.send(b'You get flag!')
        self.send(os.getenv('FLAG').encode())
    else:
        self.send(b'something wrong?')
self.request.close()