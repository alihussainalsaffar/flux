import plistlib,re,subprocess,pathlib
fake={"API_KEY":"A"+"0"*38,"GCM_SENDER_ID":"123456789012","PLIST_VERSION":"1","BUNDLE_ID":"flux.com.Flux","PROJECT_ID":"demo-flux","STORAGE_BUCKET":"demo-flux.appspot.com","IS_ADS_ENABLED":False,"IS_ANALYTICS_ENABLED":False,"IS_APPINVITE_ENABLED":False,"IS_GCM_ENABLED":False,"IS_SIGNIN_ENABLED":True,"GOOGLE_APP_ID":"1:123456789012:ios:0123456789abcdef012345"}
for d in ("Flux","Flux/Resources","Flux/App","."):
    with open(d+"/GoogleService-Info.plist","wb") as f: plistlib.dump(fake,f)
p="Flux/Resources/Info.plist"
i=plistlib.load(open(p,"rb")); i["NSAppTransportSecurity"]={"NSAllowsArbitraryLoads":True}; plistlib.dump(i,open(p,"wb"))
a=pathlib.Path("Flux/App/AppDelegate.swift"); s=a.read_text()
s=s.replace("import FirebaseCore","import FirebaseCore\nimport FirebaseAuth\nimport FirebaseFirestore",1)
s=s.replace("FirebaseApp.configure()",'''FirebaseApp.configure()
        Auth.auth().useEmulator(withHost: "127.0.0.1", port: 9099)
        let st = Firestore.firestore().settings
        st.host = "127.0.0.1:8080"; st.isSSLEnabled = false; st.cacheSettings = MemoryCacheSettings()
        Firestore.firestore().settings = st''',1); a.write_text(s)
b=pathlib.Path("Flux/App/SceneDelegate.swift"); s=b.read_text()
s=s.replace("AppNavigator.shared.startApp()","Shot.start(window)",1)+'''
enum Shot {
    static func start(_ w: UIWindow) {
        let e = ProcessInfo.processInfo.environment
        try? Auth.auth().signOut()
        let run = { DispatchQueue.main.asyncAfter(deadline: .now() + 7) { steps((e["SHOT_STEPS"] ?? "").split(separator: ",").map(String.init), w) } }
        guard let mail = e["SHOT_EMAIL"], !mail.isEmpty else { AppNavigator.shared.startApp(); run(); return }
        Auth.auth().signIn(withEmail: mail, password: e["SHOT_PASS"] ?? "") { _, err in
            print("SHOT signin", err as Any); AppNavigator.shared.startApp(); run()
        }
    }
    static func top(_ w: UIWindow) -> UIViewController? {
        var v = w.rootViewController
        while true {
            if let p = v?.presentedViewController { v = p }
            else if let t = v as? UITabBarController { v = t.selectedViewController }
            else if let n = v as? UINavigationController { v = n.topViewController }
            else { return v }
        }
    }
    static func all<T: UIView>(_ v: UIView, _ t: T.Type) -> [T] { ((v as? T).map { [$0] } ?? []) + v.subviews.flatMap { all($0, t) } }
    static func steps(_ s: [String], _ w: UIWindow) {
        guard let f = s.first else { return }
        let a = f.split(separator: ":").map(String.init); let vc = top(w)
        switch a[0] {
        case "tab": (w.rootViewController as? UITabBarController)?.selectedIndex = Int(a[1])!
        case "scroll": if let v = vc?.view, let sc = all(v, UIScrollView.self).first(where: { $0.contentSize.height > $0.bounds.height }) { sc.setContentOffset(CGPoint(x: 0, y: Int(a[1])!), animated: false) }
        case "cell":
            let ip = IndexPath(item: Int(a[2])!, section: Int(a[1])!)
            if let v = vc?.view {
                if let c = all(v, UICollectionView.self).first(where: { $0.numberOfSections > ip.section && $0.numberOfItems(inSection: ip.section) > ip.item }) { c.delegate?.collectionView?(c, didSelectItemAt: ip) }
                else if let t = all(v, UITableView.self).first(where: { $0.numberOfSections > ip.section && $0.numberOfRows(inSection: ip.section) > ip.row }) { t.selectRow(at: ip, animated: false, scrollPosition: .none); t.delegate?.tableView?(t, didSelectRowAt: ip) }
            }
        case "segue": vc?.performSegue(withIdentifier: a[1], sender: nil)
        case "button": if let v = vc?.view { all(v, UIButton.self).first { ($0.currentTitle ?? $0.configuration?.title ?? "") == a[1] }?.sendActions(for: .touchUpInside) }
        case "push": let n = UIStoryboard(name: a[1], bundle: nil).instantiateViewController(withIdentifier: a[2]); if let nav = vc?.navigationController { nav.pushViewController(n, animated: false) } else { vc?.present(UINavigationController(rootViewController: n), animated: false) }
        default: break
        }
        DispatchQueue.main.asyncAfter(deadline: .now() + 3) { steps(Array(s.dropFirst()), w) }
    }
}
'''; b.write_text(s)
