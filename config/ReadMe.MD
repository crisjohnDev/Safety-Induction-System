# Personal Creaton -> Create Different types of users on the face recognation
POST: http://device IP:8090/cgi-bin/js/person/create

type:   1: Internal Staff
        2: Visitors
        3: Blacklist

sn -> Personnel Unique identification when creating a person
name -> Personal Name
verifyStyle:    0: Any
                1: Face Only
                2: Card Only
                20: Card + Face
                21: Card + Fingerprint
                3: FingerPrint only
                30: Fingerprint + Face
                4: Password Only

# Personnel creation or Update
POST: http://device IP:8090/cgi-bin/js/person/merge

# Personnel deletion
POST: http://device IP:8090/cgi-bin/js/person/delete

# Face creation and Update
POST: http://device IP:8090/cgi-bin/js/face/merge

# Face Removal
POST: POST: http://device IP:8090/cgi-bin/js/face/delete